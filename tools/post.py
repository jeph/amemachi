# /// script
# dependencies = ["numpy", "OpenEXR", "pillow", "scipy"]
# ///
# Turns the bake (build/S.exr, A.exr, B.exr, C.exr, build/scene.json) into
#   wallpapers/left.png, right.png            the two stills, from S (rippled water)
#   scene/package/assets/*                    what the live scene composites, from A, B and C (mirror water)
#   scene/src/world.json                      camera, canal, lanes, walks, screens, depth range
# Run: uv run tools/post.py
import json, os, sys
import numpy as np
import OpenEXR
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, maximum, maximum_filter, minimum

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = lambda *p: os.path.join(ROOT, *p)
EXPOSURE = 2.0 ** -3.0
GROUPS = ["signA", "signB", "signC", "signD"]


def read(path):
    with OpenEXR.File(path, separate_channels=True) as f:
        return {k: np.asarray(v.pixels, dtype=np.float32) for p in f.parts for k, v in p.channels.items()}

def rgb(ch, layer):
    keys = [k for k in ch if k.endswith(f"{layer}.R")] or ([k for k in ch if k == "R"] if layer == "Combined" else [])
    if not keys:
        sys.exit(f"no {layer} in {sorted(ch)}")
    stem = keys[0][:-1]
    return np.stack([ch[stem + c] for c in "RGB"], axis=-1)


def lum(x):
    return x @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def blur_at(x, sigma, down):
    """Gaussian blur of x at 1/down resolution, brought back up."""
    h, w = x.shape[:2]
    s = x[: h - h % down, : w - w % down].reshape(h // down, down, w // down, down, -1).mean((1, 3))
    s = gaussian_filter(s, (sigma / down, sigma / down, 0), mode="nearest")
    im = [np.asarray(Image.fromarray(s[..., c]).resize((w, h), Image.BILINEAR)) for c in range(s.shape[-1])]
    return np.stack(im, axis=-1)


def grade(x, scale):
    """Scene-linear to display-linear: glow around what is bright, then a filmic shoulder."""
    x = np.maximum(x, 0) * EXPOSURE
    hot = x * np.clip((lum(x)[..., None] - 0.25) / 1.2, 0, 1)
    glow = sum(wt * blur_at(hot, sg * scale, dn) for wt, sg, dn in ((0.5, 4, 1), (0.34, 13, 2), (0.2, 40, 4), (0.1, 120, 8)))
    # And a diffusion filter's mist round the small lights of the quiet quarters: a window, a lamp, a lantern in the
    # dark. Where neon is about, the glow above has it already and this stands down: `busy` is how much of that glow's
    # own source lies within a street's width.
    warm = x * np.clip((lum(x)[..., None] - 0.05) / 0.25, 0, 1)
    mist = 0.5 * blur_at(warm, 7 * scale, 1) + 0.5 * blur_at(warm, 24 * scale, 2)
    busy = np.clip((blur_at(lum(hot)[..., None], 90 * scale, 8) - 0.003) / 0.011, 0, 1)
    quiet = 1 - busy * busy * (3 - 2 * busy)
    x = x + glow * 0.9 + mist * quiet * 1.6
    x = x * 0.82
    y = (x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14)       # Narkowicz's ACES fit
    g = lum(y)[..., None]
    y = g + (y - g) * 1.12                                            # a little more colour
    return np.clip(y, 0, 1)


def oetf(x):
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - 0.055)


def save(arr01, path, **kw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((np.clip(arr01, 0, 1) * 255 + 0.5).astype(np.uint8)).save(path, **kw)


A = read(B("build", "A.exr"))
Bx = read(B("build", "B.exr"))
beauty, dark = rgb(A, "Combined"), rgb(Bx, "Combined")
H, W = beauty.shape[:2]
scale = W / 7680
print("bake", W, H, "channels", len(A))

lit, unlit = grade(beauty, scale), grade(dark, scale)
delta = np.clip(lit - unlit, 0, 1)
# what the screens add when they are a plain white: on themselves, in the water, on the street. The scene tints it.
glare = np.clip(grade(rgb(read(B("build", "C.exr")), "Combined"), scale) - lit, 0, 1)

# which flicker group owns each pixel's sign light: a soft share for each of the four
shares = np.stack([lum(rgb(A, f"Combined_{g}")) for g in GROUPS], axis=-1)
shares = blur_at(np.maximum(shares, 0), 10 * scale, 4)
total = shares.sum(-1, keepdims=True)
shares = np.where(total > 1e-5, shares / np.maximum(total, 1e-5), 0.25)

zkey = [k for k in A if k.endswith(".Z") and "epth" in k] or [k for k in A if k.endswith(".Z")]
z = A[zkey[0]]
ok = z < 1e6
z0, z1 = float(z[ok].min()) - 1, float(z[ok].max()) + 1
zq = np.round(np.clip((z - z0) / (z1 - z0), 0, 1) * 65535).astype(np.uint32)
wkey = [k for k in A if ".wet." in k or k.startswith("wet.")]
wet = A[wkey[0]] if wkey else np.zeros_like(z)
wet8 = (np.clip(wet, 0, 1) * 255).astype(np.uint8)[::2, ::2]
# Rain splashes where it lands and not down a wall. Which is which is in the depth: on ground and roofs the picture
# two texels down is nearer the eye by what the slope of the view makes it, on a wall by less. The scene used to work
# that out for every pixel of every frame from a second reading of the depth; it is worked out here once, the same way.
world = json.load(open(B("build", "scene.json")))
view = world["dir"]
zh = zq[::2, ::2]
deep = zh / 65535 * (z1 - z0) + z0
below = np.concatenate([deep[2:], deep[-1:], deep[-1:]])
level = np.clip(((deep - below) * np.hypot(view[0], view[1]) + 0.18 * -view[2] - 0.12) / (0.25 - 0.12), 0, 1)
level = level * level * (3 - 2 * level)
data = np.stack([zh >> 8, zh & 255, level * 255 + 0.5], axis=-1).astype(np.uint8)

# The windows that go dark and come on in the live scene (look.py, the "lamp" pass), at half size: how much of each
# pixel's light goes when its window does, and the two numbers that tell one window from another. The pass holds
# the numbers times the window's share of the pixel, so dividing gives them back whole even at a window's edge.
lamp = {k[-1]: A[k] for k in A if ".lamp." in k or k.startswith("lamp.")}
halve = lambda a: a[: H - H % 2, : W - W % 2].reshape(H // 2, 2, W // 2, 2, *a.shape[2:]).mean((1, 3))
part, n1, n2 = (halve(np.maximum(lamp[c], 0)) for c in "RGB")
# A window is glass that reads one pair of numbers throughout. A patch that does not (two windows run together) is
# left out: lit for good.
key = np.where(part > 0.5, np.floor(n1 / np.maximum(part, 1e-6) * 255) * 256 + np.floor(n2 / np.maximum(part, 1e-6) * 255), 0)
patch, count = label(part > 0.5)
ids = np.arange(1, count + 1)
whole = minimum(key, patch, ids) == maximum(key, patch, ids)
good = np.concatenate([[False], whole])[patch]
print("lamps:", int(whole.sum()), "panes kept,", int(count - whole.sum()), "left out")
far, (iy, ix) = distance_transform_edt(~good, return_indices=True)
# More goes with a window than its glass: the glow and the mist the grade put round it, which would stand about a
# dark window like a drawn line. So the picture is graded once more with all these windows dark, and what is kept is
# the share of each pixel's light which that took away: nearly all of it on the glass, some of it round about, none
# of it a little way off. Each pixel answers to the window nearest it.
glass = np.maximum(lamp["R"], 0) * np.kron(far <= 1.5, np.ones((2, 2), dtype=bool))
without = lum(grade(beauty * (1 - 0.97 * glass[..., None]), scale))
took = np.where(lum(lit) - without > 0.002, 1 - without / np.maximum(lum(lit), 1e-4), 0)
took = halve(np.clip(took, 0, 1))
n1, n2 = (np.where(took >= 1 / 255, k[iy, ix], 0) for k in (key // 256, key % 256))
lamps = np.stack([np.zeros_like(took), n1, n2], axis=-1).astype(np.uint8)
# What is read smoothly, in a picture of its own: a window's share of its pixel's light; how wet the ground is; and how
# much of the town's mist lies at the height of what the pixel shows (main.js, misted: thickest on the water and in
# the streets, gone by the rooftops), which the scene once worked out from the depth for every pixel of every frame.
ppm = world["ppm"] * scale
height = ((H / 2 - np.arange(H) - 0.5) / ppm * world["up"][2])[:, None] + (np.clip(z, z0, z1) - world["cam_d"]) * view[2]
low = halve(np.exp(-np.maximum(height, 0) / 7))
masks = np.stack([took * 255 + 0.5, low * 255 + 0.5, wet8], axis=-1).astype(np.uint8)


def onscreen(p):
    """A place in the town: where in the picture it is, across and down, and how far from the eye, as the depth has it."""
    p = np.asarray(p, dtype=float)
    return W / 2 + p @ world["right"] * ppm, H / 2 - p @ world["up"] * ppm, world["cam_d"] + p @ view


# Of those who stand about, some stand where the town hides them from first to last, strolling or not: behind a
# building, or outside the picture. The scene is told so (a last number, 1 for whoever can be seen) and leaves them
# out. Judged as the scene would judge them, but more kindly: any corner of them that comes within a metre of
# showing, at any step of their stroll, and they are kept. (An umbrella's canopy the scene judges as a card standing
# on its holder's spot: so it is tried both ways.)
behind = maximum_filter(deep, size=3, mode="nearest")


def shows(p, d=None):
    px, py, far = onscreen(p)
    return 0 <= px < W and 0 <= py < H and (far if d is None else min(far, d)) <= behind[int(py) // 2, int(px) // 2] + 1.0


for who in world["idle"]:
    (x, y, pz), held, (dx, dy) = who[:3], who[10], who[12:14]
    steps = int(np.hypot(dx, dy) / 0.5) + 1
    seen = False
    for k in range(steps + 1):
        fx, fy = x + dx * k / steps, y + dy * k / steps
        _, foot_y, foot_d = onscreen((fx, fy, pz))
        body = [(fx + ox, fy + oy, pz + up) for up in (0.05, 0.55, 1.05, 1.6) for ox in (-0.32, 0.32) for oy in (-0.32, 0.32)]
        canopy = [(fx + np.cos(a), fy + np.sin(a), pz + 1.8) for a in np.arange(8) * np.pi / 4] + [(fx, fy, pz + 2.14)] if held else []
        seen = any(shows(p) for p in body) or any(shows(p, foot_d - (foot_y - onscreen(p)[1]) / ppm * -view[2] / world["up"][2]) for p in canopy)
        if seen:
            break
    who.append(int(seen))
print("standing about:", len(world["idle"]), "of whom never seen:", sum(1 - who[14] for who in world["idle"]))

# The scene draws the picture in tiles and leaves out of each what it has none of (main.js, `picture`): 4 for a tile
# with canal in it; for the rest 1 if it has a window that may go dark, and 2 more if any of its ground is wet. A tile
# is 12 texels of these pictures square, and has a thing in it if any texel a smooth reading within it can touch has:
# its own and one more all round.
TILE = 12


def tiles(m):
    def any_in(has):
        has = maximum_filter(has, size=3, mode="nearest")
        return has.reshape(has.shape[0] // TILE, TILE, has.shape[1] // TILE, TILE).any((1, 3))
    kinds = np.where(any_in(m[..., 2] > 0.7 * 255), 4, any_in(m[..., 0] > 0) + 2 * any_in(m[..., 2] > 0))
    print("tiles:", " ".join(f"{k}: {np.mean(kinds == k):.0%}" for k in range(5)))
    return "".join(map(str, kinds.ravel()))


tiled = {"w": W // 2 // 2 // TILE, "h": H // 2 // TILE}

assets = B("scene", "package", "assets")
h2 = W // 2
SCREEN = np.array([0.136, 0.12, 0.115], dtype=np.float32)      # what a big screen shows, on average: lamps and gaps and all (main.js, board)
signs = oetf(halve(delta))
for name, x0 in (("l", 0), ("r", h2)):
    sl = slice(x0, x0 + h2)
    # The picture, with what the screens add to it at their average colour (SCREEN: the scene changes that only in the
    # water, where it mirrors what the screens show).
    save(oetf(lit[:, sl] + glare[:, sl] * (SCREEN / 0.85)), os.path.join(assets, f"base_{name}.jpg"), quality=93, subsampling=0)
    # the signs' own light, at half size: the scene only ever takes a little of it away again (they breathe, they buzz)
    save(signs[:, x0 // 2:(x0 + h2) // 2], os.path.join(assets, f"signs_{name}.jpg"), quality=90, subsampling=0)
    sh = shares[:, sl]
    sh = sh[: H - H % 4, : h2 - h2 % 4].reshape(H // 4, 4, h2 // 4, 4, 4).mean((1, 3))
    save(sh[..., :3], os.path.join(assets, f"share_{name}.png"))
    half = slice(x0 // 2, (x0 + h2) // 2)
    Image.fromarray(data[:, half]).save(os.path.join(assets, f"depth_{name}.png"))
    Image.fromarray(lamps[:, half]).save(os.path.join(assets, f"lamps_{name}.png"))
    Image.fromarray(masks[:, half]).save(os.path.join(assets, f"masks_{name}.png"))
    tiled[name] = tiles(masks[:, half])
    print("lamps", name, len(np.unique(key[:, half][good[:, half]])), "windows")
    save(oetf(glare[::2, sl][:, ::2]), os.path.join(assets, f"screen_{name}.jpg"), quality=90)

still = grade(rgb(read(B("build", "S.exr")), "Combined"), scale)
save(oetf(still[:, :h2]), B("wallpapers", "left.png"))
save(oetf(still[:, h2:]), B("wallpapers", "right.png"))

# the water's surface for the live scene: two fields of soft noise that tile, scrolled over each other there
dice = np.random.default_rng(7)
field = lambda: sum(k * (lambda n: n / n.std())(gaussian_filter(dice.standard_normal((256, 256)), s, mode="wrap")) for k, s in ((0.65, 6.0), (0.35, 2.5)))
save(np.stack([0.5 + 0.17 * field() for _ in range(3)], axis=-1), os.path.join(assets, "waves.png"))

# the characters the live screens spell with: an 8 by 8 sheet, white on black
GLYPHS = "夢電光幻龍魂雷風月星花雨福猫夜市酒湯薬麺肉魚茶空満質鉄祭宿愛吉楽美心音海山川桜雪炎氷虹雲鳥蝶金銀鬼神天地東西南北春夏秋冬龍虎"
CELL = 64
font = ImageFont.truetype("/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc", 50)
sheet = Image.new("RGB", (CELL * 8, CELL * 8))
pen = ImageDraw.Draw(sheet)
for i, ch in enumerate(GLYPHS[:64]):
    pen.text((i % 8 * CELL + CELL / 2, i // 8 * CELL + CELL / 2), ch, font=font, fill=(255, 255, 255), anchor="mm")
sheet.save(os.path.join(assets, "glyphs.png"))
world.update(z0=z0, z1=z1, bake=[W, H], tiles=tiled, screen=SCREEN.tolist())
json.dump(world, open(B("scene", "src", "world.json"), "w"))
for f in sorted(os.listdir(assets)):
    print(f"  {f}: {os.path.getsize(os.path.join(assets, f)) / 1e6:.2f} MB")
print("depth", round(z0, 1), round(z1, 1), "wet" if wkey else "no wet pass")
