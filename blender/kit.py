# Shared pieces of the city generators: mesh accumulation, node helpers, sign lettering.
import bpy, math, random, json, os, glob, sys, time
import numpy as np
from mathutils import Vector, Matrix

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
rng = random.Random(11)
U = rng.uniform
T0 = time.time()
GROUPS = ["signA", "signB", "signC", "signD"]

BOXF = ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))
Z = Vector((0, 0, 1))

# ---------------------------------------------------------------------------------------------
# mesh accumulation
class MB:
    """Accumulates faces with per-corner float-colour attributes into one mesh object."""

    def __init__(self, name, attrs, uv=False):
        self.name, self.v, self.f, self.n = name, [], [], 0
        self.attrs = {a: [] for a in attrs}
        self.counts = []
        self.uv = [] if uv else None

    def add(self, verts, faces, uvs=None, **attr):
        base = self.n
        self.v.extend(verts)
        self.n += len(verts)
        for f in faces:
            self.f.append(tuple(base + i for i in f))
            self.counts.append(len(f))
            for a in self.attrs:
                self.attrs[a].append(attr.get(a, (0, 0, 0, 1)))
        if self.uv is not None:
            self.uv.extend(uvs if uvs is not None else [(0, 0)] * sum(len(f) for f in faces))

    def box(self, c, size, yaw=0.0, taper=(1, 1), **attr):
        cx, cy, z0 = c
        sx, sy, sz = size
        cs, sn = math.cos(yaw), math.sin(yaw)
        vs = []
        for z, tx, ty in ((z0, 1, 1), (z0 + sz, taper[0], taper[1])):
            for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                x, y = ax * sx * 0.5 * tx, ay * sy * 0.5 * ty
                vs.append((cx + x * cs - y * sn, cy + x * sn + y * cs, z))
        self.add(vs, BOXF, **attr)

    def obox(self, p, nrm, w, h, th, **attr):
        """Upright box whose front face (w x h) is centred on p and faces the horizontal normal nrm."""
        c = Vector(p) - Vector((nrm[0], nrm[1], 0)) * (th / 2)
        self.box((c.x, c.y, p[2] - h / 2), (w, th, h), math.atan2(-nrm[0], nrm[1]), **attr)

    def quad_uv(self, p, nrm, w, h, **attr):
        n = Vector((nrm[0], nrm[1], 0))
        r = Z.cross(n)
        p = Vector(p)
        vs = [p - r * w / 2 - Z * h / 2, p + r * w / 2 - Z * h / 2, p + r * w / 2 + Z * h / 2, p - r * w / 2 + Z * h / 2]
        self.add([tuple(v) for v in vs], ((0, 1, 2, 3),), uvs=[(0, 0), (1, 0), (1, 1), (0, 1)], **attr)

    def lathe(self, c, profile, n=8, **attr):
        vs, fs = [], []
        for r, z in profile:
            for i in range(n):
                a = 2 * math.pi * i / n
                vs.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + z))
        for k in range(len(profile) - 1):
            for i in range(n):
                j = (i + 1) % n
                fs.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
        fs.append(tuple(range(n - 1, -1, -1)))
        fs.append(tuple((len(profile) - 1) * n + i for i in range(n)))
        self.add(vs, fs, **attr)

    def mesh(self, verts, faces, M, **attr):
        v = verts @ M[:3, :3].T + M[:3, 3]
        self.add([tuple(x) for x in v], faces, **attr)

    def build(self, coll, material, lightgroup=""):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        counts = np.array(self.counts)
        for a, vals in self.attrs.items():
            arr = np.repeat(np.array(vals, dtype=np.float32).reshape(-1, 4), counts, axis=0)
            me.color_attributes.new(a, "FLOAT_COLOR", "CORNER").data.foreach_set("color", arr.ravel())
        if self.uv is not None:
            me.uv_layers.new(name="uv").data.foreach_set("uv", np.array(self.uv, dtype=np.float32).ravel())
        me.materials.append(material)
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        ob.lightgroup = lightgroup
        print(f"  {self.name}: {len(self.f)} faces")
        return ob


# ---------------------------------------------------------------------------------------------
# materials
def new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    m.node_tree.nodes.clear()
    return m, G(m.node_tree)


class G:
    def __init__(self, nt):
        self.nt = nt

    def n(self, t, **kw):
        nd = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def link(self, a, b):
        self.nt.links.new(a, b)

    def set(self, sock, x):
        if hasattr(x, "is_output") or hasattr(x, "links"):
            self.link(x, sock)
        else:
            sock.default_value = x

    def m(self, op, a, b=None, c=None):
        nd = self.n("ShaderNodeMath", operation=op)
        for i, x in enumerate((a, b, c)):
            if x is not None:
                self.set(nd.inputs[i], x)
        return nd.outputs[0]

    def mix(self, fac, a, b, color=False):
        nd = self.n("ShaderNodeMix", data_type="RGBA" if color else "FLOAT")
        self.set(nd.inputs["Factor"], fac)
        ia, ib = (6, 7) if color else (2, 3)
        self.set(nd.inputs[ia], a)
        self.set(nd.inputs[ib], b)
        return nd.outputs[2 if color else 0]

    def attr(self, name):
        return self.n("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name=name).outputs["Color"]

    def sep(self, col):
        nd = self.n("ShaderNodeSeparateColor")
        self.link(col, nd.inputs[0])
        return nd.outputs

    def comb(self, x, y, z):
        nd = self.n("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self.set(nd.inputs[i], v)
        return nd.outputs[0]

    def out(self, bsdf):
        o = self.n("ShaderNodeOutputMaterial")
        self.link(bsdf, o.inputs["Surface"])


# ---------------------------------------------------------------------------------------------
# sign lettering: font curves converted once to meshes, then instanced into the sign meshes
WORDS = ["らーめん", "ラーメン", "居酒屋", "酒", "さけ", "すし", "やきとり", "おでん", "たこやき", "カラオケ", "ホテル", "薬",
         "くすり", "質", "麻雀", "喫茶", "電気", "電脳", "未来", "ゲーム", "バー", "サイバー", "ネオン", "ロボ", "データ", "夜",
         "夢", "ゆめ", "龍", "幻", "影", "魂", "鬼", "狐", "ねこ", "猫", "福", "祭", "中華", "餃子", "天ぷら", "そば", "うどん",
         "珈琲", "24時間", "空", "満", "営業中", "深夜営業", "義体", "電子部品", "機械", "修理", "屋台", "市場", "食堂", "定食",
         "弁当", "温泉", "ゆ", "湯", "サウナ", "書店", "楽器", "模型", "両替", "薬局", "酒場", "横丁", "案内", "出口", "光",
         "ひかり", "雨", "あめ", "月", "星", "ほし", "夜市", "茶", "麺", "肉", "魚", "花", "風", "雷", "電", "鉄", "宿", "忍",
         "かわいい", "きらきら", "ぴかぴか", "電波", "回路", "記憶", "人工", "知能", "重力", "浮遊", "新世界", "地下街",
         "BAR", "OPEN", "24H", "NEO", "CYBER", "DATA", "ARCADE"]
# The shipping lines whose boxes stand on the docks, one for each colour in city.BOXES (None: that colour is nobody's):
# the name it paints down the side, the paint, and whether a band runs along the foot. Glyphs are made of the names
# with the signs' words, but they are kept out of WORDS, which the dice choose signs from.
LINES = [("龍海", (0.62, 0.6, 0.55), False), ("KAIUN", (0.62, 0.62, 0.6), True), ("NEKO", (0.62, 0.62, 0.58), False), ("狐運輸", (0.02, 0.02, 0.025), False),
         ("HOSHI", (0.03, 0.07, 0.28), True), ("東雲", (0.62, 0.6, 0.55), False), None]
# Words the dice may land on that a sign then does not say, and what it says instead, in the same lettering. The town
# has one arcade, with its own board (city.py): the signs that came up ARCADE elsewhere are karaoke rooms.
INSTEAD = {"ARCADE": "KARAOKE"}
GLYPH = {}


def make_glyphs(coll):
    pats = ["*W8.ttc", "*W6.ttc", "*ProN W4.ttc", "*W9.ttc", "*W4.ttc"]
    fonts = []
    for pat in pats:
        hit = sorted(glob.glob("/System/Library/Fonts/" + pat))
        if hit:
            try:
                fonts.append(bpy.data.fonts.load(hit[0], check_existing=True))
            except Exception as e:
                print("font failed", hit[0], e)
    if not fonts:
        fonts.append(bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"))
    print("fonts:", [f.name for f in fonts])
    tmp = []
    for i, word in [*enumerate(WORDS), *((WORDS.index(old), new) for old, new in INSTEAD.items()), *enumerate((line[0] for line in LINES if line), len(WORDS))]:
        latin = word.isascii()
        for vert in (False, True):
            cu = bpy.data.curves.new("txt", "FONT")
            body = word
            if vert:
                body = "\n".join(word.replace("ー", "｜"))
            cu.body = body
            cu.font = fonts[i % len(fonts)]
            cu.align_x = "CENTER"
            cu.space_line = 0.92 if not latin else 0.8
            cu.resolution_u = 3
            ob = bpy.data.objects.new("txt", cu)
            coll.objects.link(ob)
            tmp.append((word, vert, ob))
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    for word, vert, ob in tmp:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        v = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3).astype(np.float64)
        faces = [tuple(p.vertices) for p in me.polygons]
        if len(faces):
            lo, hi = v.min(0), v.max(0)
            v -= (lo + hi) / 2
            GLYPH[(word, vert)] = (v, faces, hi[0] - lo[0], hi[1] - lo[1])
        bpy.data.meshes.remove(me)
    for _, _, ob in tmp:
        cu = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.curves.remove(cu)
    print("glyph meshes:", len(GLYPH), "tris:", sum(len(g[1]) for g in GLYPH.values()))


def put_text(mb, word, vert, p, nrm, w, h, emit, col=(0, 0, 0, 1), fill=0.84):
    gl = GLYPH.get((word, vert))
    if not gl:
        return
    v, faces, bw, bh = gl
    s = min(w * fill / bw, h * fill / bh)
    n = Vector((nrm[0], nrm[1], 0))
    r = Z.cross(n)
    M = np.eye(4)
    M[:3, 0], M[:3, 1], M[:3, 2] = np.array(r) * s, np.array(Z) * s, np.array(n) * s
    M[:3, 3] = np.array(Vector(p) + n * 0.05)
    mb.mesh(v, faces, M, emit=emit, col=col)


NEON = {
    "pink": (1.0, 0.04, 0.38), "red": (1.0, 0.03, 0.03), "orange": (1.0, 0.30, 0.02), "yellow": (1.0, 0.72, 0.06),
    "green": (0.08, 1.0, 0.25), "cyan": (0.03, 0.85, 1.0), "blue": (0.08, 0.25, 1.0), "purple": (0.55, 0.08, 1.0),
    "white": (1.0, 0.93, 0.85),
}
PAL_WARM = ["pink"] * 5 + ["red"] * 5 + ["orange"] * 4 + ["yellow"] * 3 + ["cyan"] * 2 + ["green"] * 2 + ["white"] * 2 + ["purple"]
PAL_COOL = ["cyan"] * 5 + ["blue"] * 3 + ["purple"] * 4 + ["pink"] * 4 + ["white"] * 2 + ["green"] + ["orange"] * 2 + ["red"]


def neon(pal, k=1.0):
    c = NEON[rng.choice(pal)]
    return (c[0] * k, c[1] * k, c[2] * k, 1)


def sc(c, k):
    return (c[0] * k, c[1] * k, c[2] * k, 1)


DARK = (0.012, 0.012, 0.015, 1)
OFF = (0, 0, 0, 1)


def sign(SG, p, nrm, w, h, pal, vert=None, th=0.35, word=None, bright=1.0):
    """One lit sign: panel, lettering and maybe a tube border, all in one flicker group. If SG has a "halo_<group>" mesh,
    the sign also gets a card of its colour hung out in front of it: unseen by the camera, it throws the sign's light
    back onto its own wall and down into the street, as tubes standing off a wall do."""
    group = rng.choice(GROUPS)
    mb = SG[group]
    if vert is None:
        vert = h > w * 1.3
    if word is None:
        word = rng.choice(WORDS)
        for _ in range(6):
            gl = GLYPH.get((word, vert))
            if gl and (len(word) <= 4 or not vert or h / w > 3.5):
                break
            word = rng.choice(WORDS)
    word = INSTEAD.get(word, word)
    c = neon(pal)
    style = rng.random()
    halo = SG.get("halo_" + group)
    if halo is not None:
        halo.obox(Vector(p) + Vector((nrm[0], nrm[1], 0)) * (th + 0.9), nrm, w, h, 0.02, col=OFF,
                  emit=sc(c if style < 0.86 else NEON["white"], 28.0 * bright))
    if style < 0.5:       # dark box, neon lettering, tube border
        mb.obox(p, nrm, w, h, th, col=DARK, emit=sc(c, 0.05))
        put_text(mb, word, vert, p, nrm, w, h, sc(c, 26 * bright))
        c2 = neon(pal) if rng.random() < 0.5 else c
        bt = 0.07 + 0.012 * min(w, h)
        n = Vector((nrm[0], nrm[1], 0))
        r = Z.cross(n)
        pf = Vector(p) + n * 0.03
        for sx in (-1, 1):
            mb.obox(pf + r * sx * (w / 2 - bt / 2), nrm, bt, h, 0.05, col=OFF, emit=sc(c2, 20 * bright))
            mb.obox(pf + Z * sx * (h / 2 - bt / 2), nrm, w, bt, 0.05, col=OFF, emit=sc(c2, 20 * bright))
    elif style < 0.86:    # coloured lightbox, white or dark lettering
        mb.obox(p, nrm, w, h, th, col=DARK, emit=sc(c, 5.0 * bright))
        if rng.random() < 0.7:
            put_text(mb, word, vert, p, nrm, w, h, sc(NEON["white"], 24 * bright))
        else:
            put_text(mb, word, vert, p, nrm, w, h, OFF, col=(0.004, 0.004, 0.004, 1))
    else:                 # white lightbox, red or black lettering
        mb.obox(p, nrm, w, h, th, col=DARK, emit=sc(NEON["white"], 5.5 * bright))
        if rng.random() < 0.6:
            put_text(mb, word, vert, p, nrm, w, h, sc(NEON["red"], 5.0), col=(0.3, 0.0, 0.0, 1))
        else:
            put_text(mb, word, vert, p, nrm, w, h, OFF, col=(0.004, 0.004, 0.004, 1))


