# A cute isometric cyberpunk canal town, built for one orthographic 32:9 camera whose two halves
# are the left and right wallpapers. Nothing here is a real place. The plan is drawn by hand:
#
#   the Lantern Canal runs up the left screen and turns into the Grand Canal, which runs down
#   across the seam. Inside the bend is the old town: a shrine, a market lane, tiled roofs.
#   North of the Lantern Canal the tenements pile up. East of the Grand Canal is the pleasure
#   quarter round its festival square, then the towers of the exchange along the avenue, and under the
#   avenue the docks.
#
# In Blender's Scripting tab:   import runpy; runpy.run_path("<this file>")
# Rebuilds the "Cyberpunk" collection and writes build/scene.json for the live layer.
import sys, os, importlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import look

importlib.reload(look)
from look import *

HC = CW / 2
YL = 72.0                       # Lantern Canal: along X, centred on this y
XG = 10.0                       # Grand Canal: along Y, centred on this x
AV = (-101.0, -81.0)            # the avenue's y range, east of the Grand Canal
LANE = (-49.0, -41.0)           # the market lane's x range, through the old town
SHRINE = (-135.0, -8.0, -70.0, 44.0)
SQUARE = (31.0, -81.0, 75.0, -34.0)       # the festival square
PLAZA = (130.0, -81.0, 156.0, -53.0)      # the exchange's forecourt
# Taken down by hand: the two lamps the dice hung either end of the row of four shops at x 31 to 43, y -30, which sat
# unevenly about its pair of awnings from where the eye is. Where each would hang, x and y.
NO_LAMP = ((33.4, -31.0), (42.4, -31.0))
# And the small sign the dice stuck out between two balconies on a tenement over the Lantern Canal, close enough
# to the one before it to look run through its floor. Where its face was, x, y and z.
NO_BLADE = ((-143.4, 92.0, 21.65),)
WATER = [(-320.0, YL - HC, XG + HC, YL + HC), (XG - HC, -320.0, XG + HC, YL + HC)]
# what must stay in sight: nothing on the camera side of these may stand in the way
OPEN = [(-320.0, YL - HC - QW, XG + HC + QW, YL + HC + QW), (XG - HC - QW, -320.0, XG + HC + QW, YL + HC + QW),
        (XG + HC + QW, AV[0], 330.0, AV[1]), (-62.0, AV[0], XG - HC - QW, AV[1]), (LANE[0], -140.0, LANE[1], YL - HC - QW),
        SHRINE, SQUARE, PLAZA]

W_FOOD = ["らーめん", "ラーメン", "居酒屋", "酒", "さけ", "すし", "やきとり", "おでん", "たこやき", "中華", "餃子", "天ぷら", "そば", "うどん",
          "珈琲", "屋台", "食堂", "定食", "弁当", "酒場", "茶", "麺", "肉", "魚", "喫茶"]
W_LIFE = ["薬", "くすり", "質", "薬局", "書店", "楽器", "模型", "両替", "修理", "湯", "ゆ", "サウナ", "宿", "花", "市場", "横丁", "案内",
          "24時間", "営業中", "空", "満"] + W_FOOD[:12]
W_FUN = ["カラオケ", "ゲーム", "バー", "ネオン", "麻雀", "ホテル", "夢", "ゆめ", "きらきら", "ぴかぴか", "かわいい", "ねこ", "猫", "福", "祭",
         "夜", "夜市", "星", "ほし", "月", "BAR", "ARCADE", "OPEN", "24H", "深夜営業", "幻", "光", "ひかり"]
W_TECH = ["電脳", "未来", "サイバー", "ロボ", "データ", "義体", "電波", "回路", "記憶", "人工", "知能", "重力", "浮遊", "新世界", "電気", "電",
          "NEO", "CYBER", "DATA"]
W_DOCK = ["機械", "修理", "電子部品", "鉄", "出口", "案内", "空", "満", "電気", "24時間"]

K_RES = dict(sign=0.28, banner=0.26, ac=0.14, balcony=0.2, blade=0.05, canopy=0.04, lantern=0.03, shop=0.6, vend=0.2, pipes=2, fams=(5, 6, 7, 3, 4, 1), win=(0.1, 0.1, 0.4, 0.1, 0.7))
K_ENT = dict(sign=0.95, banner=0.75, ac=0.03, balcony=0.02, blade=0.12, canopy=0.05, lantern=0.02, shop=0.85, vend=0.1, pipes=1, fams=(1, 4, 0, 2), win=(0.7, 0.85, 0.55, 0.7))
K_OLD = dict(sign=0.22, banner=0.2, ac=0.06, balcony=0.12, blade=0.05, canopy=0.09, lantern=0.08, shop=0.7, vend=0.12, pipes=1, fams=(5, 6, 8, 7), win=(0.1, 0.1, 0.4))
# roof tiles: the alpha of 0.5 tells the material to lay them in courses (look.py, M_attr)
TILE = [(0.09, 0.13, 0.2, 0.5), (0.07, 0.1, 0.16, 0.5), (0.22, 0.1, 0.08, 0.5), (0.06, 0.19, 0.19, 0.5), (0.16, 0.1, 0.2, 0.5), (0.2, 0.17, 0.12, 0.5)]
BOXES = [(0.5, 0.06, 0.05), (0.05, 0.2, 0.5), (0.06, 0.38, 0.2), (0.6, 0.42, 0.04), (0.55, 0.55, 0.52), (0.6, 0.22, 0.04), (0.05, 0.35, 0.4)]
# It is night: the moon and the sky only keep the dark from going black. What is bright is lit by its own lamps and signs.
MOON, SKY = 9.0, 1.8


def build():
    scene = bpy.context.scene
    old = bpy.data.collections.get("Cyberpunk")
    if old:
        for ob in list(old.objects):
            data = ob.data
            bpy.data.objects.remove(ob)
            if data and data.users == 0:
                (bpy.data.meshes if isinstance(data, bpy.types.Mesh) else bpy.data.cameras if isinstance(data, bpy.types.Camera)
                 else bpy.data.lights).remove(data)
        bpy.data.collections.remove(old)
    coll = bpy.data.collections.new("Cyberpunk")
    scene.collection.children.link(coll)
    for lc in bpy.context.view_layer.layer_collection.children:   # the file's starting cube, lamp and camera stay, unrendered
        if lc.name == "Collection":
            lc.exclude = True

    M = make_materials()
    make_glyphs(coll)

    B = MB("Buildings", ("bp", "bq", "bo", "bc", "ba"))
    PR = MB("Props", ("col", "emit"))
    SL = MB("Paving", ("col", "emit"))
    SG = {g: MB("Signs_" + g, ("col", "emit")) for g in GROUPS + ["static"]}
    SG.update({"halo_" + g: MB("Halos_" + g, ("col", "emit")) for g in GROUPS})     # see kit.sign
    ST = SG["static"]
    screens, beacons, vents, aircons, feet = [], [], [], [], []
    tall = []      # (lot, height) of every building put up as a stack, for the ones that come to stand against it

    class Void(MB):
        """Takes whatever is drawn into it and keeps nothing: for a thing the dice must still be rolled for, so that the
        rest of the town stays as it was, though it would only stick out of the gap between two buildings."""

        def add(self, *a, **k):
            pass

    class Nowhere(dict):
        def __getitem__(self, k):
            return VOID

        def get(self, k, d=None):
            return VOID

    VOID, NOSG = Void("void", ()), Nowhere()
    running = random.Random(33)      # which air conditioners are on tonight: its own dice, so nothing else moves
    alleys = random.Random(47)       # and the lamps in the alleys: the same
    tops = random.Random(58)         # and the odds and ends kept on the roofs
    shrines = []                     # where a rooftop shrine stands, as seen: two in sight are a town's worth
    kinds = {}                       # what the roofs were given, counted, to be read in the build's log
    flats = []                       # the signs hung flat on walls: which wall (fx, where it stands), from where to where along it, from what height to what
    solids, mute = {}, [False]       # what is built to stay, by 16 m square of ground: walls, ledges, roofs (see `room`)

    def solid(x0, y0, z0, x1, y1, z1):
        if not mute[0]:
            for i in range(int(x0 // 16), int(x1 // 16) + 1):
                for j in range(int(y0 // 16), int(y1 // 16) + 1):
                    solids.setdefault((i, j), []).append((x0, y0, z0, x1, y1, z1))

    def room(x0, y0, z0, x1, y1, z1):
        """Whether this much space is clear of the walls, ledges and roofs built so far. What hangs on a wall is asked
        this first, and is not hung where it would stand in a neighbour's wall or come up through its eaves."""
        for i in range(int(x0 // 16), int(x1 // 16) + 1):
            for j in range(int(y0 // 16), int(y1 // 16) + 1):
                for s in solids.get((i, j), ()):
                    if x0 < s[3] - 0.02 and x1 > s[0] + 0.02 and y0 < s[4] - 0.02 and y1 > s[1] + 0.02 and z0 < s[5] - 0.02 and z1 > s[2] + 0.02:
                        return False
        return True

    def unbuilt(build_it):
        """Roll every die of a building and build none of it: for a lot where another building stands, so that the
        rest of the town falls as it always did. The lot stays taken, and its neighbours' walls stay blind to it."""
        keep = [(l, len(l)) for l in (flats, aircons, vents, beacons, shrines)]
        given, add = dict(kinds), MB.add
        MB.add, mute[0] = (lambda self, *a, **k: None), True
        try:
            build_it()
        finally:
            MB.add, mute[0] = add, False
            for l, n_ in keep:
                del l[n_:]
            kinds.clear()
            kinds.update(given)

    def over_signs(fx, wall, along, zz):
        """The height at which a line coming to a wall here is made fast: where it would run into a sign hung flat on
        that wall, above the sign."""
        for _ in range(4):
            hit = [s[5] for s in flats if s[0] == fx and abs(s[1] - wall) < 2.5 and s[2] - 0.4 < along < s[3] + 0.4 and s[4] - 0.3 < zz < s[5] + 0.5]
            if not hit:
                break
            zz = max(hit) + 0.8
        return zz
    walks, strips = [], []     # where the live layer's passers-by go, and the ground those strips cover
    idle, roams = [], []       # everybody else, for the live layer to stand there and fidget; and where each of them may stroll
    moored = []                # the boats tied up along the canal walls, for the live layer to mirror in the water as it does its own
    STILL = MB("StillsOnly", ("col", "emit"))
    HUNG, strings = MB("Lanterns", ("col", "emit")), []      # lanterns on strings: baked for their light, hung live to sway (final.py)
    LOADS, loads = MB("Loads", ("col", "emit")), []          # the boxes on the cranes' hooks: the same, hung live to swing
    blocks = []                                               # what stands low on the docks where nobody can walk: the cranes' trucks and sills
    booths = []                                               # the food stalls' footprints: an umbrella is kept clear of their roofs

    def aside(x, y, pad=0.7, what=None):
        """Out of the way of what stands there (`blocks`, or `what`): the nearest clear spot beside it."""
        for b in blocks if what is None else what:
            if b[0] - pad < x < b[2] + pad and b[1] - pad < y < b[3] + pad:
                to = [(x - b[0] + pad, (b[0] - pad, y)), (b[2] + pad - x, (b[2] + pad, y)), (y - b[1] + pad, (x, b[1] - pad)), (b[3] + pad - y, (x, b[3] + pad))]
                x, y = min(to)[1]
        return x, y

    def hang(tx, ty, ztop, zb, way, frame, box):
        """A box on a crane's hook: four ropes from the trolley at ztop to a spreader, and the box under it with its
        foot at zb. Drawn for the stills and for its shadow; the live scene swings its own, mostly the way the
        trolley runs (`way`), as a load does."""
        for ax, ay in ((-2.6, -1), (2.6, -1), (2.6, 1), (-2.6, 1)):
            beam(LOADS, (tx + ax * 0.5, ty + ay, ztop), (tx + ax, ty + ay, zb + 2.86), 0.08, col=DARK, emit=OFF)
        LOADS.box((tx, ty, zb + 2.56), (6.2, 2.6, 0.3), col=frame, emit=OFF)
        LOADS.box((tx, ty, zb), (6.06, 2.44, 2.56), col=(*box, 0.25), emit=OFF)
        loads.append(dict(p=[tx, ty, ztop], zb=zb, way=list(way), frame=list(frame[:3]), box=list(box)))

    paint = random.Random(11)      # dice of its own: the town is built the same with the paint or without

    def livery(p, n, colour):
        """Some boxes carry their line's name down the long side that p is the foot of, facing n. In paint, which does
        not shine. Most carry nothing: a yard where every box shouts is a yard of signs."""
        line = LINES[BOXES.index(colour)]
        if paint.random() > 0.22 or line is None:
            return
        name, ink, band = line
        put_text(PR, name, False, Vector(p) + Z * (1.55 if band else 1.3), n, 4.7, 1.45, OFF, col=(*ink, 1))
        if band:
            PR.obox(Vector(p) + Vector((n[0], n[1], 0)) * 0.03 + Z * 0.45, n, 5.5, 0.2, 0.03, col=(*ink, 1), emit=OFF)

    # --- where the live scene's passers-by go -------------------------------------------------------
    # Nobody appears or vanishes in sight. Every way begins and ends where it is not seen: off an edge of the picture,
    # behind the arcade at the head of the Grand Canal, up the alley on the north side of the festival square. (One
    # ends before the shrine's hall: there they stop a while and come away again, as they do at any end.) A way is a
    # line of points, each with how far to either side of it people keep from there on and, where the stretch from
    # there is a bridge's deck, how high that rises, so that the live scene can have them climb it. The ways share the
    # quays, the lane and the bridges, so most stretches carry several of them.
    lane_x, shrine_x = (LANE[0] + LANE[1]) / 2, (SHRINE[0] + SHRINE[2]) / 2
    SPANS = dict(shrine=((shrine_x, YL - HC - 1.5), (shrine_x, YL + HC + 1.5), 4.4, 2.6),
                 lane=((lane_x, YL - HC - 1.5), (lane_x, YL + HC + 1.5), 3.6, 2.4),
                 grand=((XG - HC - 1.5, 26.0), (XG + HC + 1.5, 26.0), 5.0, 2.8))      # each: from, to, how wide, how high in the middle
    LANDING = (6.0, 8.8, 12.0)      # the boat landing in the corner at the head of the Grand Canal: how far along each wall its apron, its steps and its foot reach

    def over(name, back=False):
        """A bridge's deck, as two points of a way. A bridge is also where people stop to look, and those stand at its
        rails (arch_bridge): the middle of the deck is for these, 1.27 m clear of whoever is at a rail. And nobody of
        the crowds stands in a bridge's mouth, or within a few steps of it."""
        a, b, wide, rise = SPANS[name]
        ex, ey = (4.5, wide / 2 + 0.3) if a[1] == b[1] else (wide / 2 + 0.3, 4.5)
        strips.append((min(a[0], b[0]) - ex, min(a[1], b[1]) - ey, max(a[0], b[0]) + ex, max(a[1], b[1]) + ey))
        a, b = (b, a) if back else (a, b)
        return [(*a, wide / 2 - 1.27, rise), (*b, wide / 2 - 1.27)]

    def way(n, *pts):
        pts = [[*p, *(0.0, 0.0)[len(p) - 2:]] for p in pts]
        for k, p in enumerate(pts[1:-1], 1):
            if p[3]:
                pts[k - 1][2] = p[2]      # the step or two up to a deck is as narrow as the deck
        for p, q in zip(pts, pts[1:]):
            if not p[3]:                  # on the ground nobody stands in their way (a deck has its own strip: over)
                w = p[2]
                strips.append((min(p[0], q[0]) - w - 0.5, min(p[1], q[1]) - w - 0.5, max(p[0], q[0]) + w + 0.5, max(p[1], q[1]) + w + 0.5))
        walks.append(dict(n=n, pts=pts))

    NQY, SQY, WQX, EQX = YL + HC + 3.2, YL - HC - 3.4, XG - HC - 4.8, XG + HC + 3.0      # the lines people keep to along the four quays
    WEST_N, WEST_S = (-174.0, NQY), (-196.0, SQY)        # off the left of the picture, along the Lantern Canal's two quays
    ARCADE = (XG + HC + QW + 9.0, NQY)                    # round the back of the arcade, which is off the top as well
    SIDE, ALLEY = (46.5, -32.6), (46.5, -14.0)            # along the north side of the festival square, and up the alley behind the hall there
    AVE_Y = AV[1] - 1.1                                    # the avenue's pavement in the old town, outside the bridge's rail,
    AVE_W = (-51.0, AVE_Y)                                 # which is off the bottom by there; the lane comes out on it
    way(24, (*WEST_N, 1.3), ARCADE)                                                                     # the north quay, end to end
    way(22, (*WEST_S, 1.3), (WQX, SQY, 1.9), (WQX, AVE_Y, 0.6), AVE_W)                                  # the south quay, and down the Grand Canal to the avenue
    way(18, (*ARCADE, 1.3), (EQX, NQY, 1.2), (EQX, SIDE[1], 0.9), (*SIDE, 1.0), ALLEY)                  # the east quay, from the arcade to the square
    way(20, (*AVE_W, 0.6), (WQX, AVE_Y, 1.9), (WQX, 26.0), *over("grand"), (EQX, 26.0, 1.2), (EQX, SIDE[1], 0.9), (*SIDE, 1.0), ALLEY)   # over the old bridge to the square
    way(14, (*WEST_S, 1.3), (WQX, SQY, 1.9), (WQX, 26.0), *over("grand"), (EQX, 26.0, 1.2), (EQX, NQY, 1.3), ARCADE)                    # and over it to the arcade
    way(28, (*AVE_W, 0.6), (lane_x, AVE_Y, 1.2), (lane_x, SQY), *over("lane"), (lane_x, NQY, 1.3), ARCADE)   # the market lane, its stone bridge, the north quay
    way(14, (*AVE_W, 0.6), (lane_x, AVE_Y, 1.2), (lane_x, SQY, 1.3), WEST_S)                            # the lane and the south quay
    way(6, (*WEST_N, 1.3), (shrine_x, NQY), *over("shrine", True), (shrine_x, SQY, 1.3), WEST_S)        # round by the red bridge
    way(18, (*ARCADE, 1.3), (shrine_x, NQY), *over("shrine", True), (shrine_x, SQY, 1.3), (WQX, SQY, 1.9), (WQX, AVE_Y, 0.6), AVE_W)
    way(10, (*WEST_N, 1.3), (shrine_x, NQY), *over("shrine", True), (shrine_x, SHRINE[3] + 5, 0.5), (shrine_x, SHRINE[1] + 20.5))    # to the shrine, through its gates
    # the avenue's pavements, from the old town to the docks: over its bridge they keep inside the rail, clear of the masts and the cabs
    for y_, in_, n_, w_, far_ in ((AV[1] - 3.0, AV[1] - 3.6, 24, 0.3, 172.0), (AV[0] + 2.7, AV[0] + 3.6, 16, 0.35, 160.0)):
        way(n_, (-50.0, y_, w_), (XG - HC - QW - 1.5, y_, 0.25), (XG - HC - QW, in_, 0.25), (XG + HC + QW, in_, 0.25), (XG + HC + QW + 1.5, y_, w_), (far_, y_))
    ROAD = (-60.0, AV[0] + 3.2, 300.0, AV[1] - 3.2)
    strips.append(ROAD)                                                              # and the road itself is the cabs'

    # --- small things ------------------------------------------------------------------------
    def in_rects(x, y, rects, pad=0.0):
        return any(r[0] - pad <= x <= r[2] + pad and r[1] - pad <= y <= r[3] + pad for r in rects)

    def hits(r, rects, pad=0.0):
        return any(r[0] < k[2] + pad and r[2] > k[0] - pad and r[1] < k[3] + pad and r[3] > k[1] - pad for k in rects)

    def sight_cap(r, lo=4.2, k=0.6):
        """How tall a lot may be before it hides one of the open places behind it."""
        cap = 1e9
        for o in OPEN:
            m = max(o[0] - r[2], o[1] - r[3], 0.0)
            if m <= min(o[2] - r[0], o[3] - r[1]):
                cap = min(cap, lo + k * m)
        return cap

    def visible(r, h):
        sx, sy = scr((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
        return abs(sx) < WM / 2 + 22 and sy < HM / 2 + 14 and sy + h * CE > -HM / 2 - 8

    def lots_in(x0, y0, x1, y1, wx=(9, 15), wy=(9, 15), gap=0.6, alley=0.12):
        def cuts(lo, hi, wr):
            out, v = [], lo
            while v < hi - 5:
                w = min(round(U(*wr)), hi - v)
                if hi - (v + w) < 5:
                    w = hi - v
                out.append((v, v + w))
                v += w + (gap if rng.random() > alley else 4.0)
            return out
        return [(a, c, b, d) for a, b in cuts(x0, x1, wx) for c, d in cuts(y0, y1, wy)]

    def wsign(p, n, w, h, pal, words, vert=None, was=None, sg=None, **kw):
        """`was`: the size this sign had before it was cut to its windows. The word is still chosen for that, so
        the dice fall as they always did and the town stays the town."""
        dw, dh = was or (w, h)
        if vert is None:
            vert = dh > dw * 1.3
        word = rng.choice(words)
        for _ in range(8):
            if (word, vert) in GLYPH and (not vert or len(word) <= 4 or dh / dw > 3.5) and (vert or len(word) <= 5 or dw / dh > 2.5):
                break
            word = rng.choice(words)
        sign(SG if sg is None else sg, Vector(p), n, w, h, pal, vert=vert, word=word, **kw)

    SCREENS = MB("ScreensLive", ("col", "emit"))

    def screen(p, nrm, w, h):
        """A display. The still wallpapers show a wash of colour and a word on it (in the stills-only mesh).
        The live scene draws its own picture there, so its bake has the screens dark, and one more pass with them a
        plain white (final.py, pass C): the difference is where a screen's light falls, in the water above all,
        and the scene tints that to match what the screen is showing."""
        out = Vector((nrm[0], nrm[1], 0))
        PR.obox(Vector(p) - out * 0.1, nrm, w + 0.7, h + 0.7, 0.5, col=DARK, emit=OFF)
        STILL.obox(p, nrm, w, h, 0.08, col=OFF, emit=sc(rng.choice([NEON["cyan"], NEON["pink"], NEON["purple"]]), 2.2))
        word = rng.choice(["未来", "電脳"]) if h > w else "新世界"
        put_text(STILL, word, h > w, Vector(p) + out * 0.1, nrm, w * 0.82, h * 0.82, sc((1, 0.95, 0.9), 9))
        SCREENS.obox(Vector(p) - out * 0.02, nrm, w, h, 0.08, col=OFF, emit=sc((1, 1, 1), 8))
        screens.append(dict(p=list(p), n=[nrm[0], nrm[1]], w=w, h=h))

    def tree(x, y, z=0.0, s=1.0, pink=True):
        PR.box((x, y, z), (0.35 * s, 0.35 * s, 2.0 * s), col=WOOD, emit=OFF)
        for q in range(rng.randint(3, 5)):
            bc_ = (0.85, 0.36, 0.55) if pink else (0.07, 0.3, 0.16)
            blob(PR, (x + U(-0.9, 0.9) * s, y + U(-0.9, 0.9) * s, z + (2.7 + U(-0.3, 0.8)) * s), U(0.8, 1.25) * s, col=c4(bc_),
                 emit=sc((1, 0.3, 0.55), 0.35) if pink else OFF)

    def person(x, y, z=0.16, kind="town", live=True, roam=None, face=None, bare=False):
        """Somebody standing about, drawn into the mesh that only the still wallpapers show: the live scene draws its
        own people from what is noted here (scene.json, "idle"), so that they can shift their feet and look about.
        Not live: the live scene has somebody of its own there. roam: the rectangle this one might stroll off in.
        bare: with no umbrella, whatever the dice say (they are thrown all the same)."""
        yaw = U(0, 3.14)
        if face is not None:      # looking somewhere on purpose (the dice are thrown all the same)
            yaw = face
        if kind == "worker":
            cc, hat = (0.6, 0.45, 0.04), (0.7, 0.7, 0.68)
        elif kind == "happi":      # festival coat and headband, out of the rain
            cc, hat = rng.choice([(0.05, 0.12, 0.4), (0.45, 0.05, 0.06)]), (0.7, 0.7, 0.68)
        elif kind == "suit":
            cc, hat = rng.choice([(0.02, 0.02, 0.03), (0.04, 0.05, 0.08), (0.1, 0.1, 0.12)]), (0.01, 0.01, 0.015)
        else:
            cc = rng.choice([(0.02, 0.02, 0.03), (0.05, 0.05, 0.08), (0.3, 0.05, 0.08), (0.05, 0.12, 0.3), (0.4, 0.3, 0.06), (0.35, 0.33, 0.3)])
            hat = (0.01, 0.01, 0.015)
        STILL.box((x, y, z), (0.62, 0.46, 1.05), yaw, taper=(0.85, 0.85), col=c4(cc), emit=OFF)
        STILL.box((x, y, z + 1.05), (0.54, 0.54, 0.5), yaw, col=c4(rng.choice(SKIN)), emit=OFF)
        STILL.box((x, y, z + 1.42), (0.6, 0.6, 0.18), yaw, col=c4(hat), emit=OFF)
        over, held, lit = hat, 0, 0.0      # the live one's second colour: the umbrella's if one is held, else the hat's
        if kind not in ("worker", "happi") and (k := rng.random()) < 0.84:
            if kind == "suit":
                uc, glow = rng.choice([(0.02, 0.02, 0.03), (0.02, 0.02, 0.03), (0.6, 0.62, 0.66)]), False
            elif kind == "shrine":
                uc, glow = rng.choice([(0.55, 0.03, 0.05), (0.7, 0.66, 0.6)]), False
            else:
                uc = rng.choice([(0.6, 0.62, 0.66), (0.6, 0.62, 0.66), (0.55, 0.03, 0.05), (0.6, 0.45, 0.04), (0.04, 0.3, 0.55), (0.5, 0.1, 0.35),
                                 (0.02, 0.02, 0.03), (0.05, 0.4, 0.3)])
                glow = k < 0.16
            neon = rng.choice([NEON["pink"], NEON["cyan"], NEON["yellow"]]) if glow else None
            if not bare:
                # held low, close over the head, as the live ones are (scene/src/main.js, canopy): the near edge hides the head
                STILL.box((x, y, z + 1.5), (0.06, 0.06, 0.5), col=DARK, emit=OFF)
                STILL.lathe((x, y, z + 1.8), [(1.0, 0.0), (0.06, 0.34)], n=8, col=c4(uc), emit=sc(neon, 0.9) if glow else OFF)
                over, held, lit = (neon if glow else uc), 1, (0.9 if glow else 0.0)
        if live:
            idle.append([round(v, 3) for v in (x, y, z, yaw, *cc, *over[:3], held, lit, 0.0, 0.0)])
            roams.append(roam)

    def free(x, y, pad=0.5):
        return not in_rects(x, y, WATER, 0.9) and not in_rects(x, y, feet, pad)

    def still(draw, *a, **kw):
        """Draw into the mesh that only the still wallpapers show (final.py hides it from the live scene's bake):
        the cabs that the live scene draws itself, moving. The dice roll the same either way."""
        nonlocal PR, ST
        keep, PR, ST = (PR, ST), STILL, STILL
        draw(*a, **kw)
        PR, ST = keep

    def nobody(place, *a, **kw):
        """Throw the dice as for placing people, and place none."""
        nonlocal STILL
        keep, STILL, n = STILL, MB("Nobody", ("col", "emit")), len(idle)
        place(*a, **kw)
        STILL = keep
        del idle[n:], roams[n:]

    def crowd(x0, y0, x1, y1, n, kind="town", shut=()):
        """shut: where stalls have gone up since these dice were first thrown. Whoever they put there is not there."""
        for _ in range(n):
            x, y = U(x0, x1), U(y0, y1)
            if free(x, y):
                x, y = aside(x, y)
                if in_rects(x, y, shut, 0.5):
                    nobody(person, x, y, kind=kind)
                    continue
                x, y = aside(x, y, 1.1, booths)      # an umbrella's reach clear of a stall's roof; between two stalls too close for that, no umbrella
                person(x, y, kind=kind, live=not in_rects(x, y, strips), roam=(x0, y0, x1, y1), bare=in_rects(x, y, booths, 1.0))     # the live scene has its own walking in the strips

    def lamp(x, y, c=(1, 0.75, 0.45), h=3.6):
        PR.box((x, y, 0), (0.18, 0.18, h), col=DARK, emit=OFF)
        ST.lathe((x, y, h), [(0.1, 0), (0.34, 0.15), (0.34, 0.5), (0.1, 0.62)], n=8, col=OFF, emit=sc(c, 10))

    def stall(x, y, n):
        """A food stall whose counter faces n."""
        yaw = math.atan2(-n[0], n[1]) + math.pi
        o = (x, y, 0.0)
        ac_ = rng.choice(BRIGHT)
        lbox(PR, o, yaw, (0, -0.5, 0), (2.6, 1.0, 1.0), col=WOOD, emit=OFF)
        for k in (-1, 1):
            for q in (-1, 1):
                lbox(PR, o, yaw, (k * 1.3, q * 0.9, 0), (0.12, 0.12, 2.5), col=DARK, emit=OFF)
        lbox(PR, o, yaw, (0, 0, 2.5), (3.2, 2.5, 0.3), taper=(0.8, 0.8), col=c4(ac_), emit=OFF)
        fx_, fy_ = rot(yaw, 0, 0.92)
        ST.obox((x + fx_, y + fy_, 1.75), n, 2.4, 1.0, 0.05, col=OFF, emit=sc((1, 0.72, 0.4), 4.5))   # lit back wall
        for k in (-1, 0, 1):      # a short curtain across the front
            lbox(PR, o, yaw, (k * 0.85, -1.0, 1.85), (0.7, 0.04, 0.6), col=c4(rng.choice([(0.05, 0.1, 0.35), (0.5, 0.05, 0.05), ac_])), emit=OFF)
        lx, ly = rot(yaw, 1.5, -1.05)
        lantern(ST, (x + lx, y + ly, 2.4), 0.3)
        feet.append((x - 1.8, y - 1.8, x + 1.8, y + 1.8))
        booths.append(feet[-1])
        dice = rng.getstate()      # and somebody working it, behind the counter and under its roof: so in a festival coat and with no umbrella (the dice are put back after)
        px, py = rot(yaw, 0, 0.38)
        person(x + px, y + py, kind="happi", face=math.atan2(n[1], n[0]))
        rng.setstate(dice)
        if rng.random() < 0.4:
            vents.append((x, y, 3.0))

    def boat(x, y, yaw):
        hc = rng.choice([(0.25, 0.12, 0.05), (0.08, 0.2, 0.25), (0.3, 0.06, 0.06), (0.25, 0.2, 0.08)])
        o = (x, y, WATER_Z - 0.15)
        lbox(PR, o, yaw, (0, 0, 0), (1.7, 6.4, 0.9), taper=(1.3, 1.12), col=c4(hc), emit=OFF)
        lbox(PR, o, yaw, (0, -0.4, 0.9), (1.9, 3.0, 1.35), col=c4(rng.choice(BRIGHT), 0.6), emit=OFF)
        lbox(PR, o, yaw, (0, -0.4, 2.25), (2.3, 3.5, 0.3), taper=(0.7, 0.9), col=c4(rng.choice(BRIGHT), 0.45), emit=OFF)
        moored.append([x, y, *rot(yaw, 0, 1)])      # where, and which way its bow points (scene/src/main.js mirrors these boxes)
        lx, ly = rot(yaw, 0, 2.7)
        PR.box((x + lx, y + ly, o[2] + 0.9), (0.1, 0.1, 1.6), col=DARK, emit=OFF)
        lantern(ST, (x + lx, y + ly, o[2] + 2.4), 0.32)

    def torii(mb, o, yaw, s=1.0):
        """A gate you walk through along its local Y; o is the middle of its foot."""
        for k in (-1, 1):
            lbox(mb, o, yaw, (k * 2.3 * s, 0, 0), (0.5 * s, 0.5 * s, 4.7 * s), col=RED, emit=OFF)
        lbox(mb, o, yaw, (0, 0, 3.5 * s), (5.6 * s, 0.35 * s, 0.4 * s), col=RED, emit=OFF)
        lbox(mb, o, yaw, (0, 0, 4.5 * s), (6.6 * s, 0.6 * s, 0.5 * s), col=RED, emit=OFF)
        lbox(mb, o, yaw, (0, 0, 5.0 * s), (7.2 * s, 0.75 * s, 0.22 * s), col=DARK, emit=OFF)

    def arch_bridge(a, b, width, rise, deck_col=WOOD, rail_col=RED, n=10, folk=3, lamps=True, crossing=0, stone=False):
        a, b = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0))
        d = (b - a).normalized()
        side = Z.cross(d)
        zt = lambda f: 0.25 + rise * (1 - (2 * f - 1) ** 2)
        # what the deck is made of (look.py, M_attr): flagstones, or planks laid across the way it runs
        deck = (*deck_col[:3], 0.9 if stone else 0.7 if abs(d.y) > abs(d.x) else 0.8)
        for q in range(n):
            p0, p1 = a.lerp(b, q / n) + Z * zt(q / n), a.lerp(b, (q + 1) / n) + Z * zt((q + 1) / n)
            vs = [tuple(pq + side * s_ * width / 2 + Z * z_) for pq in (p0, p1) for s_, z_ in ((-1, -0.45), (1, -0.45), (1, 0.0), (-1, 0.0))]
            PR.add(vs, BOXF, col=deck, emit=OFF)
            for k in (-1, 1):
                sh = side * (k * (width / 2 - 0.12))
                beam(PR, p0 + sh + Z * 1.0, p1 + sh + Z * 1.0, 0.2, col=rail_col, emit=OFF)
                beam(PR, p0 + sh, p0 + sh + Z * 1.0, 0.16, col=rail_col, emit=OFF)
        if lamps:
            for e in (a, b):
                for k in (-1, 1):
                    p = e + side * (k * width / 2)
                    PR.box((p.x, p.y, 0.2), (0.3, 0.3, 2.6), col=rail_col, emit=OFF)
                    lantern(ST, (p.x, p.y, 3.7), 0.36, (1, 0.5, 0.15))
        span, at_rail = (b - a).length, []
        taken = lambda f, k: any(k_ == k and abs(f_ - f) * span < 1.2 for f_, k_ in at_rail)
        for q in range(folk):      # stopped at a rail to look out over the water; the middle of the deck is left to those crossing
            f = U(0.15, 0.85)
            k = 1 if U(-width / 2 + 0.8, width / 2 - 0.8) > 0 else -1
            for _ in range(12):      # not where somebody stands already: the other rail then, or a step or two along
                if not taken(f, k):
                    break
                k, f = (-k, f) if not taken(f, -k) else (k, min(f + 1.3 / span, 0.92))
            at_rail.append((f, k))
            p = a.lerp(b, f) + side * (k * (width / 2 - 0.55))
            person(p.x, p.y, zt(f) + 0.05, face=math.atan2(side.y * k, side.x * k))
        dice = rng.getstate()      # and for the still wallpapers a few caught half way over (the live scene has its own: cross), with the dice put back after
        for f, k in ((0.3, -1), (0.63, 1), (0.82, -1))[:crossing]:
            p = a.lerp(b, f) + side * (k * (width / 2 - 1.27) * 0.7)
            person(p.x, p.y, zt(f) + 0.05, live=False)
        rng.setstate(dice)

    def roof_extra(px_, py_, z, room):
        """One of the things a roof collects, in a cell of it `room` metres across: dishes, sun panels, the washing, a
        stair head, gas bottles, ducts, a bench among pots, a glasshouse under grow lights, a tub, a pigeon loft."""
        k = tops.choice("ddssllbbccuueegwo" if room >= 3.4 else "ddcc")
        kinds[k] = kinds.get(k, 0) + 1
        grey = (0.36, 0.37, 0.4, 1)
        ux, uy = ((1, 0), (0, 1))[tops.random() < 0.5]       # which way it lies
        at = lambda a, b=0.0: (px_ + a * ux - b * uy, py_ + a * uy + b * ux)
        size = lambda a, b, c: (a if ux else b, b if ux else a, c)
        if k == "d":      # a dish or two, looking at the sky
            n = tops.randint(1, 2)
            for q in range(n):
                s_, (x, y) = tops.uniform(0.7, 1.0), at((q - (n - 1) / 2) * 1.9)
                PR.box((x, y, z + 0.1), (0.12, 0.12, 0.9), col=METAL, emit=OFF)
                PR.lathe((x, y, z + 1.0), [(0.06, 0), (0.8 * s_, 0.28 * s_), (0.84 * s_, 0.28 * s_)], n=10, col=(0.55, 0.56, 0.6, 1), emit=OFF)
                PR.box((x, y, z + 1.0), (0.05, 0.05, 0.55 * s_), col=DARK, emit=OFF)
        elif k == "s":    # sun panels on a low frame
            n = tops.randint(2, 3)
            for q in range(n):
                x, y = at((q - (n - 1) / 2) * 1.25)
                PR.box((x, y, z + 0.1), size(0.9, 1.5, 0.38), col=METAL, emit=OFF)
                PR.box((x, y, z + 0.47), size(1.2, 1.95, 0.04), col=(0.5, 0.5, 0.52, 1), emit=OFF)
                PR.box((x, y, z + 0.5), size(1.1, 1.85, 0.05), col=(0.012, 0.025, 0.08, 1), emit=OFF)
        elif k == "l":    # the washing, on a line between two poles
            a, b = at(-1.45), at(1.45)
            for x, y in (a, b):
                PR.box((x, y, z + 0.1), (0.08, 0.08, 2.0), col=METAL, emit=OFF)
            beam(PR, (*a, z + 2.0), (*b, z + 2.0), 0.04, col=DARK, emit=OFF)
            for q in range(tops.randint(3, 5)):
                x, y = at(-1.1 + q * 0.55)
                PR.box((x, y, z + 2.0 - 0.75), size(0.42, 0.05, 0.72), col=c4(tops.choice(BRIGHT + [(0.7, 0.7, 0.7), (0.75, 0.72, 0.65)])), emit=OFF)
        elif k == "b":    # the head of the stairs: a door with a light over it
            PR.box((px_, py_, z), (2.2, 2.6, 2.4), col=(0.2, 0.2, 0.22, 1), emit=OFF)
            PR.box((px_, py_, z + 2.4), (2.5, 2.9, 0.15), col=DARK, emit=OFF)
            if ux:
                ST.obox((px_, py_ - 1.31, z + 1.1), NY, 0.9, 1.9, 0.04, col=OFF, emit=sc((1, 0.72, 0.4), 2.5))
                ST.box((px_ + 0.75, py_ - 1.4, z + 2.1), (0.2, 0.2, 0.2), col=OFF, emit=sc((1, 0.7, 0.4), 12))
            else:
                ST.obox((px_ - 1.11, py_, z + 1.1), NX, 0.9, 1.9, 0.04, col=OFF, emit=sc((1, 0.72, 0.4), 2.5))
                ST.box((px_ - 1.2, py_ + 0.75, z + 2.1), (0.2, 0.2, 0.2), col=OFF, emit=sc((1, 0.7, 0.4), 12))
        elif k == "c":    # gas bottles in a row
            n = tops.randint(3, 4)
            bc_ = tops.choice([(0.5, 0.08, 0.05), (0.1, 0.3, 0.15), (0.5, 0.5, 0.5), (0.55, 0.4, 0.05)])
            for q in range(n):
                x, y = at((q - (n - 1) / 2) * 0.56)
                PR.lathe((x, y, z + 0.1), [(0.22, 0), (0.22, 1.15), (0.08, 1.4)], n=8, col=c4(bc_), emit=OFF)
        elif k == "u":    # a run of duct, up out of the roof and along to a fan
            PR.box(at(0) + (z + 0.25,), size(2.8, 0.6, 0.55), col=grey, emit=OFF)
            PR.box(at(1.1) + (z + 0.25,), (0.6, 0.6, 1.6), col=grey, emit=OFF)
            PR.box(at(-1.55) + (z + 0.1,), (0.95, 0.95, 0.8), col=METAL, emit=OFF)
            PR.lathe(at(-1.55) + (z + 0.9,), [(0.36, 0), (0.36, 0.06)], n=8, col=DARK, emit=OFF)
        elif k == "e":    # a bench between two pots, and a lamp on the floor
            PR.box(at(0, 0.6) + (z + 0.1,), size(1.7, 0.45, 0.42), col=WOOD, emit=OFF)
            for a in (-1.2, 1.2):
                x, y = at(a, 0.6)
                PR.box((x, y, z + 0.1), (0.45, 0.45, 0.4), col=(0.3, 0.14, 0.08, 1), emit=OFF)
                blob(PR, (x, y, z + 0.85), 0.42, col=(0.06, 0.28, 0.1, 1), emit=OFF)
            ST.box(at(-0.2, -0.5) + (z + 0.1,), (0.3, 0.3, 0.42), col=OFF, emit=sc((1, 0.6, 0.25), 6))
        elif k == "g":    # a glasshouse under grow lights
            c = tops.choice([(1, 0.25, 0.75), (0.5, 1, 0.6)])
            PR.box((px_, py_, z + 0.1), size(2.6, 1.9, 0.15), col=DARK, emit=OFF)
            ST.box((px_, py_, z + 0.25), size(2.4, 1.7, 1.3), col=OFF, emit=sc(c, 1.6))
            ST.box((px_, py_, z + 1.55), size(2.4, 1.7, 0.5), taper=(1, 0.05) if ux else (0.05, 1), col=OFF, emit=sc(c, 1.2))
            for a in (-1.2, 0, 1.2):
                PR.box(at(a) + (z + 0.25,), size(0.07, 1.78, 1.36), col=DARK, emit=OFF)
        elif k == "w":    # a tub of lit water
            PR.box((px_, py_, z + 0.1), size(3.0, 2.2, 0.55), col=(0.5, 0.5, 0.52, 1), emit=OFF)
            ST.box((px_, py_, z + 0.62), size(2.6, 1.8, 0.05), col=OFF, emit=sc((0.1, 0.8, 0.9), 2.2))
        else:             # "o": a pigeon loft on legs
            for a in (-0.7, 0.7):
                for b in (-0.45, 0.45):
                    PR.box(at(a, b) + (z + 0.1,), (0.08, 0.08, 0.5), col=DARK, emit=OFF)
            PR.box((px_, py_, z + 0.6), size(1.7, 1.2, 1.0), col=c4(tops.choice(BRIGHT), 0.45), emit=OFF)
            PR.box((px_, py_, z + 1.6), size(1.9, 1.4, 0.35), taper=(0.8, 0.3) if ux else (0.3, 0.8), col=DARK, emit=OFF)

    def roof(r, z, wall, rich=1.0, kinds="tavskgpx"):
        """Parapet, roof deck and whatever people keep up there. kinds: tank, air, vent, shack, sKylight, garden, parasol, shrine."""
        x0, y0, x1, y1 = r
        w, d = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        deck = rng.choice([(0.09, 0.1, 0.13), (0.13, 0.12, 0.12), (0.06, 0.1, 0.11), (0.12, 0.09, 0.13)])
        PR.box((cx, cy, z), (w, d, 0.12), col=c4(deck), emit=OFF)
        for bx_, by_, sx_, sy_ in ((cx, y0 + 0.15, w, 0.3), (cx, y1 - 0.15, w, 0.3), (x0 + 0.15, cy, 0.3, d), (x1 - 0.15, cy, 0.3, d)):
            PR.box((bx_, by_, z), (sx_, sy_, 0.7), col=c4(wall, 0.7), emit=OFF)
        solid(x0, y0, z, x1, y1, z + 0.7)
        if rng.random() < 0.4 * rich:      # tube light along the two edges facing the camera
            c = neon(PAL_COOL + PAL_WARM, 16)
            ST.box((cx, y0 - 0.08, z + 0.5), (w, 0.14, 0.14), col=OFF, emit=c)
            ST.box((x0 - 0.08, cy, z + 0.5), (0.14, d, 0.14), col=OFF, emit=c)
        nxs, nys = max(1, int((w - 1.2) / 3.6)), max(1, int((d - 1.2) / 3.6))
        cells = [(i, j) for i in range(nxs) for j in range(nys)]
        rng.shuffle(cells)
        cwx, cwy = (w - 1.2) / nxs, (d - 1.2) / nys
        used = max(1, int(len(cells) * U(0.45, 0.85) * min(rich, 1.2)))
        for i, j in cells[:used]:
            px_, py_ = x0 + 0.6 + (i + 0.5) * cwx, y0 + 0.6 + (j + 0.5) * cwy
            k = rng.choice(kinds)
            if k == "t":      # water tank on legs
                tc = rng.choice([(0.3, 0.12, 0.06), (0.06, 0.2, 0.22), (0.3, 0.27, 0.2), (0.18, 0.19, 0.22)])
                for ax, ay in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    PR.box((px_ + ax * 0.8, py_ + ay * 0.8, z), (0.18, 0.18, 1.0), col=DARK, emit=OFF)
                PR.lathe((px_, py_, z + 1.0), [(1.25, 0), (1.25, 2.0), (0.2, 2.6)], n=10, col=c4(tc), emit=OFF)
            elif k == "a":    # air conditioners
                units = [(U(-0.7, 0.7), U(-0.7, 0.7)) for _ in range(rng.randint(1, 3))]
                row = (1, 0) if cwx >= cwy else (0, 1)      # side by side along the roomier way, never one in another
                for q, (ox, _) in enumerate(units):
                    s_ = (q - (len(units) - 1) / 2) * 1.25 + ox * 0.04
                    ax_, ay_ = px_ + s_ * row[0] + units[0][1] * 0.4 * row[1], py_ + s_ * row[1] + units[0][1] * 0.4 * row[0]
                    PR.box((ax_, ay_, z + 0.1), (1.1, 1.1, 0.9), col=(0.36, 0.37, 0.4, 1), emit=OFF)
                    PR.lathe((ax_, ay_, z + 1.0), [(0.42, 0), (0.42, 0.06)], n=8, col=DARK, emit=OFF)
                    if running.random() < 0.7:      # the rest are off, or broken
                        aircons.append((ax_, ay_, z + 1.1))
            elif k == "x":    # antenna with a beacon
                ah = U(4, 10)
                PR.box((px_, py_, z), (0.2, 0.2, ah), col=METAL, emit=OFF)
                for q in (0.55, 0.75):
                    PR.box((px_, py_, z + ah * q), (1.4, 0.08, 0.08), yaw=U(0, 3), col=METAL, emit=OFF)
                if rng.random() < 0.6:
                    beacons.append((px_, py_, z + ah + 0.2))
            elif k == "s":    # a shack with a lit window and a tin roof
                PR.box((px_, py_, z), (2.8, 2.8, 2.3), col=c4(rng.choice(BRIGHT), 0.6), emit=OFF)
                PR.box((px_, py_, z + 2.3), (3.3, 3.3, 0.5), taper=(0.75, 0.75), col=c4(rng.choice(BRIGHT), 0.5), emit=OFF)
                wc_ = rng.choice([(1, 0.72, 0.35), (0.4, 0.9, 1.0), (1, 0.4, 0.7)])
                ST.obox((px_, py_ - 1.42, z + 1.3), NY, 1.3, 1.0, 0.05, col=OFF, emit=sc(wc_, 5))
                ST.obox((px_ - 1.42, py_, z + 1.3), NX, 1.3, 1.0, 0.05, col=OFF, emit=sc(wc_, 5))
            elif k == "g":    # a garden: bushes, or a blossom tree
                PR.box((px_, py_, z + 0.1), (3.0, 3.0, 0.28), col=(0.03, 0.1, 0.04, 1), emit=OFF)
                if rng.random() < 0.55:
                    tree(px_, py_, z + 0.3, 1.0, rng.random() < 0.75)
                else:
                    for q in range(rng.randint(2, 4)):
                        blob(PR, (px_ + U(-1, 1), py_ + U(-1, 1), z + 0.75), U(0.45, 0.7), col=(0.06, 0.25, 0.1, 1), emit=OFF)
            elif k == "k":    # skylight
                PR.box((px_, py_, z + 0.1), (2.7, 2.7, 0.3), col=DARK, emit=OFF)
                ST.box((px_, py_, z + 0.4), (2.3, 2.3, 0.05), col=OFF,
                       emit=sc(rng.choice([(1, 0.72, 0.35), (0.4, 0.9, 1.0), (1, 0.4, 0.7), (0.6, 0.45, 1)]), 3.2))
                PR.box((px_, py_, z + 0.42), (2.4, 0.1, 0.06), col=DARK, emit=OFF)
                PR.box((px_, py_, z + 0.42), (0.1, 2.4, 0.06), col=DARK, emit=OFF)
            elif k == "p":    # a table under a parasol, with a lantern
                PR.box((px_, py_, z), (0.1, 0.1, 2.3), col=METAL, emit=OFF)
                PR.lathe((px_, py_, z + 2.0), [(1.5, 0), (0.05, 0.55)], n=8, col=c4(rng.choice(BRIGHT)), emit=OFF)
                PR.lathe((px_, py_, z + 0.1), [(0.6, 0.75), (0.6, 0.85)], n=8, col=WOOD, emit=OFF)
                lantern(ST, (px_ + 0.5, py_ - 0.5, z + 1.9), 0.22)
            elif k == "h":    # a rooftop shrine: little gate, little house. Two in sight, well apart and clear of the edges
                # of both displays, are a town's worth; any other roof that would have had one keeps something else.
                # They have no rule to face one way, and of the two each looks down a different street.
                sx, sy = scr(px_, py_, z)
                if len(shrines) < 2 and 3 < abs(sx) < WM / 2 - 3 and abs(sy) < HM / 2 - 3 and all(math.hypot(sx - u, sy - v) > 40 for u, v in shrines):
                    shrines.append((sx, sy))
                    if len(shrines) == 1:
                        torii(PR, (px_, py_ - 0.9, z + 0.12), 0.0, 0.42)
                        PR.box((px_, py_ + 0.7, z + 0.12), (1.1, 0.9, 0.9), col=WOOD, emit=OFF)
                        PR.box((px_, py_ + 0.7, z + 1.0), (1.6, 1.4, 0.45), taper=(0.3, 0.6), col=c4((0.08, 0.1, 0.12)), emit=OFF)
                    else:
                        torii(PR, (px_ - 0.9, py_, z + 0.12), math.pi / 2, 0.42)
                        PR.box((px_ + 0.7, py_, z + 0.12), (0.9, 1.1, 0.9), col=WOOD, emit=OFF)
                        PR.box((px_ + 0.7, py_, z + 1.0), (1.4, 1.6, 0.45), taper=(0.6, 0.3), col=c4((0.08, 0.1, 0.12)), emit=OFF)
                else:
                    roof_extra(px_, py_, z, min(cwx, cwy))
            else:             # "v": a vent stack that steams
                PR.lathe((px_, py_, z + 0.1), [(0.5, 0), (0.5, 1.5), (0.65, 1.5), (0.65, 1.8)], n=8, col=METAL, emit=OFF)
                if rng.random() < 0.5:
                    vents.append((px_, py_, z + 2.0))
        for i, j in cells[used:]:      # and of the cells left bare, some are not
            if tops.random() < 0.4:
                roof_extra(x0 + 0.6 + (i + 0.5) * cwx, y0 + 0.6 + (j + 0.5) * cwy, z, min(cwx, cwy))

    def tile_roof(r, z, tiers=1, col=None, glow=True):
        """A tiled roof with deep eaves: one hip, or stacked like a pagoda."""
        x0, y0, x1, y1 = r
        cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        tile = col or rng.choice(TILE)
        for i in range(tiers):
            k = 1.0 - i * 0.26
            ew, ed = w * k * 1.2 + 0.8, d * k * 1.2 + 0.8
            PR.box((cx, cy, z), (ew, ed, 0.9), taper=(0.8, 0.8), col=tile, emit=OFF)
            solid(cx - ew / 2, cy - ed / 2, z - 0.2, cx + ew / 2, cy + ed / 2, z + 0.9)
            if glow:
                ST.box((cx, cy, z - 0.2), (w * k * 1.16 + 0.6, d * k * 1.16 + 0.6, 0.18), col=OFF, emit=sc(NEON["orange"], 8))
            if i < tiers - 1:
                PR.box((cx, cy, z + 0.9), (w * k * 0.62, d * k * 0.62, 2.6), col=RED, emit=OFF)
                solid(cx - w * k * 0.31, cy - d * k * 0.31, z + 0.9, cx + w * k * 0.31, cy + d * k * 0.31, z + 3.5)
                ST.obox((cx, cy - d * k * 0.31 - 0.03, z + 2.2), NY, w * k * 0.45, 1.1, 0.05, col=OFF, emit=sc((1, 0.75, 0.4), 5))
                ST.obox((cx - w * k * 0.31 - 0.03, cy, z + 2.2), NX, d * k * 0.45, 1.1, 0.05, col=OFF, emit=sc((1, 0.75, 0.4), 5))
                z += 3.5
        k = 1.0 - (tiers - 1) * 0.26
        PR.box((cx, cy, z + 0.9), (w * k * 0.96, d * k * 0.96, 1.2 + 0.12 * min(w, d) * k), taper=(0.08, 0.08) if tiers > 1 else ((1, 0.06) if w > d else (0.06, 1)),
               col=tile, emit=OFF)
        solid(cx - w * k * 0.48, cy - d * k * 0.48, z + 0.9, cx + w * k * 0.48, cy + d * k * 0.48, z + 2.1 + 0.12 * min(w, d) * k)
        return z

    def decorate(r, z, ch, pal, rich, ground, words, K, blind=(0.0, 0.0), hung=None, alley=(0.0, 0.0, 0.0, 0.0), head=0.1):
        """Dress the two camera-side faces of one chunk: signs, balconies, coolers, awnings, pipes.
        blind: how far up each of the two faces is hard against the next building (see stack).
        hung: the flat signs already on the building, by face, as the eye places them.
        head: how far below the top of the chunk a sign must stop, to be clear of the ledge or the eaves there."""
        x0, y0, x1, y1 = r
        hung = {True: [], False: []} if hung is None else hung
        for fx in (True, False):
            L = (y1 - y0) if fx else (x1 - x0)
            n = NX if fx else NY
            nb = max(1, round(L / 3.2))
            bw = L / nb
            nf = max(1, round(ch / FH))
            hb = blind[0] if fx else blind[1]
            hs = max(hb, alley[0] if fx else alley[1])      # nor a sign flat on a wall that only an alley sees

            def pt(u, zz, out):
                return (x0 - out, y0 + u, zz) if fx else (x0 + u, y0 - out, zz)

            def reach(u0, u1, z0, z1, out):      # the space taken by a thing standing out so far from this wall
                return (x0 - out, y0 + u0, z0, x0 - 0.03, y0 + u1, z1) if fx else (x0 + u0, y0 - out, z0, x0 + u1, y0 - 0.03, z1)

            def fbox(mb, u, zz, out, along, deep, tall, **attr):
                mb.box(pt(u, zz, out), (deep, along, tall) if fx else (along, deep, tall), **attr)

            # A sign flat on the wall covers whole windows, never half of one: it is cut to the bays and storeys it
            # hides, less a margin of wall. And since the eye looks down across the wall, a thing standing off it by some
            # distance seems that far along and that far down from where it is fixed; so it is fixed that much the other
            # way, and sits square on its windows as seen (which are a little above the middle of their storey). That
            # would lift the top of a sign on a chunk's top storey into the ledge there, which stands out about as far as
            # the sign does: such a sign is cut short of the ledge by `head`, which still hides the glass. The chunks of
            # a building step in and out, so two signs that are apart on their walls can still meet in the eye: a sign
            # that would touch one hung before it, or stand in something built, gives up storeys from its foot, or is
            # not hung at all (the dice roll for it all the same).
            def flush(b0, sb, fl0, sf, was, vert=None):
                def fit(f_, s_):
                    u, zz, w, h = (b0 + sb / 2) * bw, z + (f_ + s_ / 2) * FH, sb * bw - 0.5, s_ * FH - 0.8
                    eu, ez = (y0 + u - x0, zz + 0.1 + x0) if fx else (x0 + u - y0, zz + 0.1 + y0)      # where the eye puts it, whichever wall it is on
                    cut = head + 0.04 if f_ + s_ >= nf else 0.0
                    # what is hung (its middle along the wall and up it, its width and height), and what the eye sees
                    return (u - 0.34, zz + 0.44 - cut / 2, w, h - cut), (eu - w / 2, ez - h / 2, eu + w / 2, ez + h / 2)

                upright = was[1] > was[0] * 1.3 if vert is None else vert
                gone, f_, s_ = z + fl0 * FH < hs, fl0, sf
                while not gone:
                    (um, zm, w, h), box = fit(f_, s_)
                    if not hits(box, hung[fx], 0.45) and room(*reach(um - w / 2, um + w / 2, zm - h / 2, zm + h / 2, 0.45)):
                        hung[fx].append(box)
                        break
                    f_, s_ = f_ + 1, s_ - 1
                    gone = s_ < 1 or (upright and s_ * FH - 0.8 < 1.3 * (sb * bw - 0.5))
                if gone:
                    um, zm, w, h = fit(fl0, sf)[0]
                else:
                    mid = (y0 if fx else x0) + um
                    flats.append((fx, x0 if fx else y0, mid - w / 2, mid + w / 2, zm - h / 2, zm + h / 2))
                wsign(pt(um, zm, 0.34), n, w, h, pal, words, vert=vert, was=was, th=0.36, sg=NOSG if gone else None)     # proud of the pipes

            used = set()
            f0 = 1 if ground else 0
            if nf - f0 >= 1 and rng.random() < K["sign"] * rich:      # a big sign over several bays
                sb, sf = rng.randint(1, min(3, nb)), rng.randint(1, min(3, nf - f0))
                b0, fl0 = rng.randint(0, nb - sb), rng.randint(f0, nf - sf)
                flush(b0, sb, fl0, sf, (sb * bw * 0.92, sf * FH * 0.88))
                used |= {(b, f) for b in range(b0, b0 + sb) for f in range(fl0, fl0 + sf)}
            if nf - f0 >= 2 and rng.random() < K["banner"] * rich:    # a tall banner down one bay
                sf = rng.randint(2, min(5, nf - f0))
                b0, fl0 = rng.randint(0, nb - 1), rng.randint(f0, nf - sf)
                if not any((b0, f) in used for f in range(fl0, fl0 + sf)):
                    flush(b0, 1, fl0, sf, (min(bw * 0.8, 2.6), sf * FH * 0.92), vert=True)
                    used |= {(b0, f) for f in range(fl0, fl0 + sf)}
            t1 = K["ac"]
            t2 = t1 + K["balcony"]
            t3 = t2 + K["blade"] * (1 + 0.5 * rich)
            t4 = t3 + K["canopy"]
            t5 = t4 + K["lantern"]
            for f in range(nf):
                zf = z + f * FH
                for b_ in range(nb):
                    if (b_, f) in used:
                        continue
                    uc = (b_ + 0.5) * bw
                    k = rng.random()
                    # how far out the thing in this bay will stand; it is not put where that would be in something built
                    far = 1.5 if ground and f == 0 else 0.6 if k < t1 else 1.12 if k < t2 else 0.0 if k < t3 else 1.2 if k < t4 else 1.1 if k < t5 else 0.0
                    clear = zf >= hb and (not far or room(*reach(uc - bw * 0.47, uc + bw * 0.47, zf + 0.32, zf + FH - 0.05, far)))
                    P_, S_, G_ = (PR, ST, None) if clear else (VOID, VOID, NOSG)
                    if ground and f == 0:
                        if k < K["shop"]:                  # a shopfront spilling light, under an awning
                            wc_ = rng.choice([(1, 0.75, 0.42), (1, 0.6, 0.3), (0.5, 0.92, 1.0), (1, 0.45, 0.7)])
                            S_.obox(pt(uc, zf + 1.45, 0.05), n, bw * 0.78, 2.3, 0.06, col=OFF, emit=sc(wc_, U(3.5, 6.5)))
                            if rng.random() < 0.7:
                                fbox(P_, uc, zf + 2.85, 0.75, bw * 0.94, 1.5, 0.2, col=c4(rng.choice(BRIGHT)), emit=OFF)
                            if rng.random() < 0.25:
                                at = pt(uc + bw * 0.3, zf + 2.8, 1.0)
                                lantern(VOID if any(abs(at[0] - x) < 0.5 and abs(at[1] - y) < 0.5 for x, y in NO_LAMP) else S_, at, 0.3)
                        elif k < K["shop"] + K["vend"]:    # a vending machine or two against the wall
                            for q in range(rng.randint(1, 2)):
                                vc = rng.choice([(0.7, 0.72, 0.75), (0.6, 0.04, 0.05), (0.05, 0.2, 0.55), (0.05, 0.4, 0.25)])
                                fbox(P_, uc + (q - 0.5) * 1.15, zf + 0.12, 0.45, 1.0, 0.8, 1.95, col=c4(vc), emit=OFF)
                                S_.obox(pt(uc + (q - 0.5) * 1.15, zf + 1.35, 0.86), n, 0.8, 1.1, 0.03, col=OFF,
                                        emit=sc(rng.choice([(0.8, 0.95, 1.0), (1, 0.9, 0.7)]), 6))
                        continue
                    if k < t1:          # air conditioner
                        fbox(P_, uc + U(-0.25, 0.25) * bw, zf + 0.25, 0.3, 0.95, 0.55, 0.62, col=(0.36, 0.37, 0.4, 1), emit=OFF)
                    elif k < t2:        # balcony, with plants or the washing
                        bc_ = c4(rng.choice(BRIGHT), 0.5)
                        fbox(P_, uc, zf + 0.5, 0.55, bw * 0.86, 1.1, 0.14, col=bc_, emit=OFF)
                        fbox(P_, uc, zf + 0.64, 1.05, bw * 0.86, 0.1, 0.85, col=bc_, emit=OFF)
                        if rng.random() < 0.5:
                            blob(P_, pt(uc + U(-0.3, 0.3) * bw, zf + 1.05, 0.7), 0.36, col=(0.06, 0.28, 0.1, 1), emit=OFF)
                        elif rng.random() < 0.6:
                            for q in range(3):
                                fbox(P_, uc + (q - 1) * bw * 0.22, zf + 1.6, 0.95, 0.5, 0.04, 0.7, col=c4(rng.choice(BRIGHT + [(0.7, 0.7, 0.7)])), emit=OFF)
                    elif k < t3 and f + f0 > 0:    # a small sign sticking out, facing the camera
                        # on two brackets from the middle of the pier between this window and the last, so out of
                        # neither's glass and clear of what hangs in either bay; and under the ledge above, not up through it
                        bh, bwid = U(2.2, 3.0), U(0.9, 1.3)
                        ub = max(b_ * bw - 0.125, 0.15)
                        zc = zf + FH / 2 + 0.2
                        if f == nf - 1:
                            zc = min(zc, z + ch - head - bh / 2)
                        at = pt(ub, zc, 0.25 + bwid / 2)
                        if any(max(abs(a - b) for a, b in zip(at, p)) < 0.5 for p in NO_BLADE) or not room(*reach(ub, ub + 0.25, zc - bh / 2, zc + bh / 2, 0.25 + bwid)):
                            P_, G_ = VOID, NOSG
                        wsign(at, NY if fx else NX, bwid, bh, pal, words, vert=True, th=0.25, sg=G_)
                        for q in (-0.36, 0.36):
                            fbox(P_, ub + 0.125, zc + q * bh, 0.15, 0.08, 0.3, 0.08, col=DARK, emit=OFF)
                    elif k < t4:        # canopy
                        fbox(P_, uc, zf + 2.75, 0.6, bw * 0.9, 1.2, 0.16, col=c4(rng.choice(BRIGHT)), emit=OFF)
                    elif k < t5:        # lantern on a bracket
                        fbox(P_, uc, zf + 2.7, 0.4, 0.08, 0.8, 0.08, col=DARK, emit=OFF)
                        lantern(S_, pt(uc, zf + 2.7, 0.75), 0.3, rng.choice([(1, 0.2, 0.03), (1, 0.45, 0.08), (1, 0.75, 0.5)]))
            for q in range(rng.randint(0, K["pipes"])):   # pipes up the bay lines
                pc = rng.choice([(0.2, 0.21, 0.24), (0.3, 0.12, 0.05), (0.05, 0.22, 0.25), (0.4, 0.3, 0.05)])
                fbox(VOID if z < hb else PR, rng.randint(0, nb) * bw, z, 0.16, 0.26, 0.26, ch, col=c4(pc), emit=OFF)

    def wall_attrs(cr, wall, lit=None, ribbon=None, win=None, bay=3.2, blind=(0.0, 0.0), alley=(0.0, 0.0, 0.0, 0.0)):
        w, d = cr[2] - cr[0], cr[3] - cr[1]
        shut = round(blind[0] / FH) + 256 * round(blind[1] / FH)      # storeys without windows, on the two camera-side faces (look.py)
        gaps = round(alley[2] * 4) + 64 * round(alley[3] * 4)           # how wide the alley those two faces look into, if they do
        return dict(bp=(rng.random(), U(0.38, 0.78) if lit is None else lit, (1.0 if rng.random() < 0.22 else 0.0) if ribbon is None else ribbon, 1),
                    bq=(w / max(1, round(w / bay)), d / max(1, round(d / bay)), rng.random() if win is None else win, 1),
                    bo=(cr[0], cr[1], shut, 1), bc=c4(wall), ba=(alley[0], alley[1], gaps, 1))

    def stack(r, h, pal, words, K, rich=1.0, cap=None, kinds="tavskgpx"):
        """A building as a pile of differently painted chunks, each a few storeys."""
        x0, y0, x1, y1 = r
        fam = WALLS[rng.choice(K["fams"])]
        winpal = rng.choice(K["win"])
        z, first = 0.0, True
        h = max(FH, round(h / FH) * FH)
        cr, hung = r, {True: [], False: []}
        # A side hard against the building before it (a gap, not an alley) is a blind wall as far up as that one
        # stands: no windows, nothing hung on it. All that showed of them was a sliver in the gap, cut by the neighbour.
        blind = (max([t for n, t in tall if 0 <= x0 - n[2] <= 1.0 and min(y1, n[3]) - max(y0, n[1]) >= 0.8 * (y1 - y0)], default=0.0),
                 max([t for n, t in tall if 0 <= y0 - n[3] <= 1.0 and min(x1, n[2]) - max(x0, n[0]) >= 0.8 * (x1 - x0)], default=0.0))
        # A side that looks across an alley at the building before it: how high that one stands, and how wide the gap.
        # The wall is a little darker down in there, rather fewer of its windows are lit, and those that are throw their
        # light on the wall round them (look.py): which is what shows the eye a gap and not two buildings joined. Along a
        # row the lots stand square to each other, so one neighbour faces the whole side; behind a row, the back lane is
        # faced by several, and counts if they cover most of it.
        side = [(x0 - n[2], t) for n, t in tall if 1.0 < x0 - n[2] <= 6.0 and min(y1, n[3]) - max(y0, n[1]) >= 0.8 * (y1 - y0)]
        back = [(y0 - n[3], t, min(x1, n[2]) - max(x0, n[0])) for n, t in tall if 1.0 < y0 - n[3] <= 6.0 and min(x1, n[2]) > max(x0, n[0])]
        back = back if sum(b[2] for b in back) >= 0.7 * (x1 - x0) else []
        alley = (max([t for _, t in side], default=0.0), min([b[1] for b in back], default=0.0),
                 min([g_ for g_, _ in side], default=0.0), min([b[0] for b in back], default=0.0))
        if alley[2] >= 3.0 and alleys.random() < 0.8:      # a lamp on the wall a little way in, for the alley to be seen by
            lc = alleys.choice([(1, 0.62, 0.3), (1, 0.62, 0.3), (1, 0.35, 0.12), (0.45, 0.85, 1.0), (1, 0.4, 0.7)])
            ly = y0 + alleys.uniform(1.2, 2.2)
            PR.box((x0 - 0.35, ly, 3.55), (0.7, 0.08, 0.08), col=DARK, emit=OFF)
            lantern(ST, (x0 - 0.7, ly, 3.55), 0.3, lc, 16)
        while z < h - 0.1:
            ch = rng.randint(2, 5) * FH
            if h - z - ch < FH * 1.5:
                ch = h - z
            if not first:
                j = lambda: U(-0.7, 0.9)
                cr = (x0 + max(j(), -0.3), y0 + max(j(), -0.3), x1 - j(), y1 - j())
            if rng.random() < 0.3:
                fam = WALLS[rng.choice(K["fams"])]
            wall = rng.choice(fam)
            w, d = cr[2] - cr[0], cr[3] - cr[1]
            B.box(((cr[0] + cr[2]) / 2, (cr[1] + cr[3]) / 2, z), (w, d, ch),
                  **wall_attrs(cr, wall, win=winpal if rng.random() < 0.8 else None, blind=blind, alley=alley))
            decorate(cr, z, ch, pal, rich, first, words, K, blind, hung, alley, head=0.32 if cap == "tile" and z + ch > h - 0.1 else 0.1)
            solid(cr[0], cr[1], z, cr[2], cr[3], z + ch)
            z += ch
            if z < h - 0.1:
                # the ledge stands on the chunk below it, and its tube of light runs along its face: what hangs on the
                # top storey under it stops short of it (decorate, `head`)
                tc = c4(wall, 1.7) if rng.random() < 0.7 else c4(rng.choice(BRIGHT), 0.7)
                PR.box(((cr[0] + cr[2]) / 2, (cr[1] + cr[3]) / 2, z), (w + 0.7, d + 0.7, 0.3), col=tc, emit=OFF)
                solid(cr[0] - 0.35, cr[1] - 0.35, z, cr[2] + 0.35, cr[3] + 0.35, z + 0.3)
                if rng.random() < 0.22 * rich:
                    c = neon(pal, 15)
                    ST.box(((cr[0] + cr[2]) / 2, cr[1] - 0.4, z + 0.09), (w + 0.7, 0.12, 0.12), col=OFF, emit=c)
                    ST.box((cr[0] - 0.4, (cr[1] + cr[3]) / 2, z + 0.09), (0.12, d + 0.7, 0.12), col=OFF, emit=c)
            first = False
        if cap == "tile":
            tile_roof(cr, z, rng.randint(1, 2))
        else:
            roof(cr, z, wall, rich, kinds)
        feet.append(r)
        tall.append((r, z))
        return z

    def machiya(r, floors=1):
        """An old wooden town house: dark boards, paper windows, a tiled roof."""
        x0, y0, x1, y1 = r
        cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        wood = rng.choice([(0.09, 0.05, 0.035), (0.12, 0.07, 0.04), (0.06, 0.045, 0.04), (0.3, 0.26, 0.2)])
        h = floors * 3.0
        PR.box((cx, cy, 0), (w, d, h), col=c4(wood), emit=OFF)
        solid(x0, y0, 0, x1, y1, h)
        for f in range(floors):
            for fx in (True, False):
                L = d if fx else w
                n = NX if fx else NY
                p = (x0 - 0.04, cy, f * 3.0 + 1.6) if fx else (cx, y0 - 0.04, f * 3.0 + 1.6)
                ST.obox(p, n, L * 0.7, 1.5, 0.05, col=OFF, emit=sc((1, 0.68, 0.32), U(2.6, 4.2)))
                for q in range(int(L * 0.7 / 0.7) + 1):      # the lattice in front of the paper
                    u = -L * 0.35 + q * 0.7
                    pp = (x0 - 0.1, cy + u, f * 3.0 + 0.85) if fx else (cx + u, y0 - 0.1, f * 3.0 + 0.85)
                    PR.box(pp, (0.07, 0.07, 1.5), col=c4(wood, 0.6), emit=OFF)
            if f < floors - 1:
                PR.box((cx, cy, f * 3.0 + 2.85), (w + 1.5, d + 1.5, 0.3), taper=(0.85, 0.85), col=rng.choice(TILE), emit=OFF)
                solid(x0 - 0.75, y0 - 0.75, f * 3.0 + 2.85, x1 + 0.75, y1 + 0.75, f * 3.0 + 3.15)
        tile_roof(r, h, 1, glow=False)
        if rng.random() < 0.3:      # a lamp at the corner, so the lanes glow
            lamp(x0 - 0.45, y0 - 0.45, rng.choice([(1, 0.6, 0.25), (1, 0.75, 0.45), (1, 0.4, 0.2)]), 3.2)
        k = rng.random()
        if k < 0.3:
            lantern(ST, (x0 - 0.5, cy + U(-0.3, 0.3) * d, 2.7), 0.3, rng.choice([(1, 0.2, 0.03), (1, 0.5, 0.12)]))
        elif k < 0.5:
            # on the boards beside the paper window, not across it; fixed where it will be seen there (see `flush`); under
            # the eaves, not up into them; and not hung at all where the house next door has its own eaves in the way
            sx_ = x0 + w * 0.075 - 0.3
            wsign((sx_, y0 - 0.25, 1.72), NY, 0.9, 2.0, PAL_WARM, W_LIFE, vert=True, th=0.2, was=(0.9, 2.3),
                  sg=None if room(sx_ - 0.45, y0 - 0.5, 0.72, sx_ + 0.45, y0 - 0.05, 2.72) else NOSG)
        elif k < 0.65:
            blob(PR, (x0 - 0.6, y0 + 1.0, 0.5), 0.4, col=(0.06, 0.28, 0.1, 1), emit=OFF)
        feet.append(r)

    def glass_tower(r, h, fam, pal=PAL_COOL, logo=None, win=0.55):
        """A sleek tower: bands of glass, a lit lobby, fins of light up the corners, a crown."""
        x0, y0, x1, y1 = r
        cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
        wall = WALLS[fam]
        B.box((cx, cy, 0), (w + 1.6, d + 1.6, 2 * FH), **wall_attrs((x0 - 0.8, y0 - 0.8, x1 + 0.8, y1 + 0.8), wall[2], lit=0.95, ribbon=1.0, win=0.9, bay=4.0))
        ST.obox((cx, y0 - 0.85, 1.9), NY, w * 0.8, 3.0, 0.06, col=OFF, emit=sc((0.75, 0.9, 1.0), 4.5))
        ST.obox((x0 - 0.85, cy, 1.9), NX, d * 0.8, 3.0, 0.06, col=OFF, emit=sc((0.75, 0.9, 1.0), 4.5))
        PR.box((cx, cy, 2 * FH), (w + 2.2, d + 2.2, 0.4), col=c4(wall[1], 1.6), emit=OFF)
        z, cr = 2 * FH, r
        steps = [0.62, 0.86, 1.0] if h > 60 else [1.0]
        for i, f in enumerate(steps):
            z1 = round(h * f / FH) * FH
            B.box(((cr[0] + cr[2]) / 2, (cr[1] + cr[3]) / 2, z), (cr[2] - cr[0], cr[3] - cr[1], z1 - z),
                  **wall_attrs(cr, wall[i % 3], lit=U(0.45, 0.7), ribbon=1.0, win=win if rng.random() < 0.8 else 0.9, bay=3.6))
            c = neon(pal, 14)
            for px_, py_ in ((cr[0] - 0.1, cr[1] - 0.1), (cr[2], cr[1] - 0.1), (cr[0] - 0.1, cr[3])):
                ST.box((px_, py_, z + 0.5), (0.3, 0.3, z1 - z - 0.5), col=OFF, emit=c)
            z = z1
            PR.box(((cr[0] + cr[2]) / 2, (cr[1] + cr[3]) / 2, z), (cr[2] - cr[0] + 0.6, cr[3] - cr[1] + 0.6, 0.5), col=c4(wall[1], 1.5), emit=OFF)
            ST.box(((cr[0] + cr[2]) / 2, cr[1] - 0.35, z + 0.1), (cr[2] - cr[0] + 0.6, 0.14, 0.3), col=OFF, emit=c)
            ST.box((cr[0] - 0.35, (cr[1] + cr[3]) / 2, z + 0.1), (0.14, cr[3] - cr[1] + 0.6, 0.3), col=OFF, emit=c)
            cr = (cr[0] + 2.2, cr[1] + 2.2, cr[2] - 2.2, cr[3] - 2.2)
        PR.box((cx, cy, z), (0.5, 0.5, 14), taper=(0.2, 0.2), col=METAL, emit=OFF)
        beacons.append((cx, cy, z + 14.3))
        if logo:      # the house mark, low enough to read: a dark panel over whole panes, bays wide and storeys tall
            s_ = min(w, d) * 0.5
            pf = math.ceil((s_ + 0.4) / FH)
            zc = (round(min(h * 0.55, 34.0) / FH - pf / 2) + pf / 2) * FH
            for fx, n, L in ((True, NX, d), (False, NY, w)):
                nbay = max(1, round(L / 3.6))
                bw = L / nbay
                pb = min(nbay, math.ceil((s_ + 0.4) / bw))
                pb += (nbay - pb) % 2      # as many bays left of it as right: a panel of whole bays is only in the middle of its face then
                uc = ((nbay - pb) // 2 + pb / 2) * bw - 0.3      # fixed where it will be seen square on them (see `flush`)
                # (and a quarter of a metre short at the top: on the tower's first step it would reach into the ledge there)
                p = (x0 - 0.3, y0 + uc, zc + 0.175) if fx else (x0 + uc, y0 - 0.3, zc + 0.175)
                PR.obox(p, n, pb * bw - 0.4, pf * FH - 0.65, 0.4, col=DARK, emit=OFF)
                put_text(SG[rng.choice(GROUPS)], logo, False, Vector(p) + Vector((n[0], n[1], 0)) * 0.05, n, s_, s_, neon(pal, 26))
        feet.append(r)

    def megatower(m, i, phrase, fam, col_c):
        """A trunk that leaves the top of the picture: ring terraces, a column of giant characters, a screen."""
        mx, my = (m[0] + m[2]) / 2, (m[1] + m[3]) / 2
        z, w = 0.0, m[2] - m[0]
        hw = w / 2
        while z < 300:
            ch = FH * (10 if z == 0 else rng.randint(9, 14))
            a = dict(bp=(rng.random(), U(0.4, 0.65), 1.0 if z > 0 and rng.random() < 0.5 else 0.0, 1), bq=(w / 8, w / 8, rng.choice([0.5, 0.55, 0.9]), 1),
                     bo=(mx - w / 2, my - w / 2, 0, 1), bc=c4(rng.choice(WALLS[fam])))
            B.box((mx, my, z), (w, w, ch), **a)
            z += ch
            PR.box((mx, my, z - 0.6), (w + 6, w + 6, 1.2), col=c4(WALLS[fam][2], 0.8), emit=OFF)      # ring terrace
            c = sc(col_c, 18)
            ST.box((mx, my - w / 2 - 2.9, z - 0.9), (w + 6, 0.3, 0.3), col=OFF, emit=c)
            ST.box((mx - w / 2 - 2.9, my, z - 0.9), (0.3, w + 6, 0.3), col=OFF, emit=c)
            for q in range(8):      # a garden on the terrace
                tx, ty = mx - w / 2 - 1.8, my + U(-0.5, 0.5) * w
                if rng.random() < 0.5:
                    tx, ty = mx + U(-0.5, 0.5) * w, my - w / 2 - 1.8
                if rng.random() < 0.6:
                    blob(PR, (tx, ty, z + 0.9), 0.9, col=(0.07, 0.3, 0.16, 1), emit=OFF)
                else:
                    ST.lathe((tx, ty, z + 0.6), [(0.1, 0), (0.3, 0.2), (0.3, 0.6), (0.1, 0.8)], n=8, col=OFF, emit=sc((0.6, 0.9, 1.0), 8))
            w = max(20.0, w - rng.choice([0, 0, 2, 4]))
        bw = hw / 4      # the trunk's bays at the foot, eight to a side
        for fx in (True, False):
            n = NX if fx else NY
            # the characters, each on a dark panel two bays wide and two storeys tall; and the screen, three bays by five
            # storeys: all of them over whole windows, and fixed where they will be seen square on them (see `flush`)
            gs = 5.6
            for q, chh in enumerate(phrase):
                zc = (8 - 2 * q) * FH + 0.3
                p = (mx - hw - 0.3, my - hw + 2 * bw - 0.3, zc) if fx else (mx - hw + 6 * bw - 0.3, my - hw - 0.3, zc)
                PR.obox(p, n, 2 * bw - 0.4, 2 * FH - 0.4, 0.5, col=DARK, emit=OFF)
                put_text(SG[GROUPS[(q + i) % 4]], chh, False, Vector(p) + Vector((n[0], n[1], 0)) * 0.05, n, gs, gs, sc(col_c, 28))
            p = (mx - hw - 0.3, my - hw + 5.5 * bw - 0.22, 5.5 * FH + 0.22) if fx else (mx - hw + 2.5 * bw - 0.22, my - hw - 0.3, 5.5 * FH + 0.22)
            screen(p, n, 3 * bw - 1.1, 5 * FH - 1.1)
            p = (mx - hw - 0.05, my, 1.9) if fx else (mx, my - hw - 0.05, 1.9)
            ST.obox(p, n, w - 2, 3.0, 0.08, col=OFF, emit=sc((0.75, 0.9, 1.0), 5))
        beacons.append((mx, my, z + 3))
        feet.append(m)

    def bulbs(a, b, n, cols=((1, 0.8, 0.3), (1, 0.3, 0.6), (0.3, 0.9, 1.0)), k=16):
        a, b = Vector(a), Vector(b)
        for i in range(n):
            p = a.lerp(b, (i + 0.5) / n)
            ST.box((p.x, p.y, p.z), (0.28, 0.28, 0.28), col=OFF, emit=sc(cols[i % len(cols)], k))

    def lucky_cat(cx, cy, z):
        o, yaw = (cx, cy, z), -math.pi / 4
        f = (-1 / R2, -1 / R2)       # it looks straight at the camera
        white, pinkc, ink = (0.8, 0.78, 0.74, 1), (0.9, 0.35, 0.45, 1), (0.01, 0.01, 0.01, 1)
        ST.lathe((cx, cy, z - 0.05), [(5.3, 0), (5.3, 0.16)], n=16, col=OFF, emit=sc(NEON["pink"], 12))
        lbox(PR, o, yaw, (0, 0, 0), (5.2, 4.4, 4.6), taper=(0.9, 0.9), col=white, emit=OFF)
        lbox(PR, o, yaw, (0, -0.1, 4.6), (5.6, 4.6, 4.0), col=white, emit=OFF)
        for k in (-1, 1):
            lbox(PR, o, yaw, (k * 1.9, 0, 8.6), (1.6, 1.2, 1.6), taper=(0.15, 0.5), col=white, emit=OFF)
            lbox(PR, o, yaw, (k * 1.9, -0.5, 8.6), (0.9, 0.3, 1.0), taper=(0.15, 0.5), col=pinkc, emit=OFF)
            ex, ey = rot(yaw, k * 1.3, -2.42)
            PR.obox((cx + ex, cy + ey, z + 6.9), f, 0.55, 0.95, 0.1, col=ink, emit=OFF)
            wx, wy = rot(yaw, k * 2.2, -2.42)
            for q in (-0.3, 0.3):
                PR.obox((cx + wx, cy + wy, z + 6.0 + q), f, 1.5, 0.07, 0.06, col=ink, emit=OFF)
        nx_, ny_ = rot(yaw, 0, -2.44)
        PR.obox((cx + nx_, cy + ny_, z + 6.2), f, 0.5, 0.36, 0.1, col=pinkc, emit=OFF)
        PR.obox((cx + nx_, cy + ny_, z + 5.75), f, 0.08, 0.5, 0.08, col=ink, emit=OFF)
        lbox(PR, o, yaw, (0, -0.05, 4.2), (5.9, 4.9, 0.7), col=RED, emit=OFF)                 # collar
        bx_, by_ = rot(yaw, 0, -2.75)
        ST.lathe((cx + bx_, cy + by_, z + 3.5), [(0.2, 0), (0.6, 0.3), (0.6, 0.8), (0.2, 1.1)], n=8, col=(0.6, 0.45, 0.05, 1), emit=sc((1, 0.7, 0.1), 3))
        lbox(PR, o, yaw, (2.9, -0.6, 5.2), (1.3, 1.4, 4.6), col=white, emit=OFF)               # the beckoning arm
        lbox(PR, o, yaw, (2.9, -1.1, 9.0), (1.5, 1.6, 1.4), col=white, emit=OFF)
        lbox(PR, o, yaw, (-2.7, -1.2, 1.2), (1.3, 1.6, 2.6), col=white, emit=OFF)
        kx, ky = rot(yaw, -0.4, -2.3)                                                           # a gold coin on the belly
        PR.obox((cx + kx, cy + ky, z + 2.0), f, 2.3, 3.2, 0.25, col=(0.6, 0.42, 0.05, 1), emit=sc((1, 0.7, 0.1), 0.5))
        put_text(SG["signA"], "福", False, Vector((cx + kx, cy + ky, z + 2.0)) + Vector((f[0], f[1], 0)) * 0.05, f, 2.2, 2.6, sc(NEON["red"], 12))

    def noodle_bowl(cx, cy, z):
        china, pinkc = (0.75, 0.74, 0.7, 1), (0.9, 0.35, 0.45, 1)
        ST.lathe((cx, cy, z - 0.05), [(5.3, 0), (5.3, 0.16)], n=16, col=OFF, emit=sc(NEON["cyan"], 12))
        PR.lathe((cx, cy, z), [(1.9, 0), (2.2, 0.5)], n=16, col=china, emit=OFF)
        PR.lathe((cx, cy, z + 0.5), [(2.2, 0), (3.7, 1.4)], n=16, col=china, emit=OFF)
        PR.lathe((cx, cy, z + 1.9), [(3.7, 0), (4.3, 0.9)], n=16, col=RED, emit=OFF)
        PR.lathe((cx, cy, z + 2.8), [(4.3, 0), (4.6, 0.6)], n=16, col=china, emit=OFF)
        ST.lathe((cx, cy, z + 3.4), [(4.3, 0), (4.3, 0.1)], n=16, col=(0.5, 0.25, 0.05, 1), emit=sc((1, 0.5, 0.12), 1.3))   # broth
        PR.lathe((cx - 1.9, cy - 0.6, z + 3.5), [(1.0, 0), (1.0, 0.3)], n=10, col=(0.8, 0.8, 0.78, 1), emit=OFF)                 # fish cake
        PR.lathe((cx - 1.9, cy - 0.6, z + 3.8), [(0.5, 0), (0.5, 0.06)], n=8, col=pinkc, emit=OFF)
        PR.lathe((cx + 0.3, cy - 2.4, z + 3.5), [(0.9, 0), (0.9, 0.35)], n=10, col=(0.82, 0.8, 0.75, 1), emit=OFF)                 # egg
        PR.lathe((cx + 0.3, cy - 2.4, z + 3.85), [(0.5, 0), (0.5, 0.06)], n=8, col=(0.8, 0.45, 0.03, 1), emit=sc((1, 0.6, 0.1), 0.6))
        PR.box((cx + 2.6, cy + 1.6, z + 3.4), (0.2, 2.2, 2.4), yaw=0.5, col=(0.01, 0.03, 0.02, 1), emit=OFF)                       # seaweed
        for q in range(6):
            blob(PR, (cx - 2.6 + U(-0.6, 0.6), cy + 2.2 + U(-0.6, 0.6), z + 3.7), 0.3, col=(0.1, 0.4, 0.12, 1), emit=OFF)
        tip = Vector((cx + 0.4, cy + 0.4, z + 9.0))
        for k in (-0.35, 0.35):       # chopsticks holding a hank of noodles up
            beam(PR, tip + RIGHT * k, tip + RIGHT * (k * 2.5 + 5.5) + Z * 5.5, 0.26, col=(0.3, 0.1, 0.04, 1), emit=OFF)
        for q in range(7):
            a_ = tip + Vector((U(-0.35, 0.35), U(-0.35, 0.35), U(-0.2, 0.2)))
            b_ = Vector((cx + 0.4 + U(-1.2, 1.2), cy + 0.4 + U(-1.2, 1.2), z + 3.45))
            m_ = a_.lerp(b_, 0.5) + Vector((U(-0.5, 0.5), U(-0.5, 0.5), 0))
            beam(PR, a_, m_, 0.2, col=(0.8, 0.62, 0.2, 1), emit=sc((1, 0.75, 0.3), 0.5))
            beam(PR, m_, b_, 0.2, col=(0.8, 0.62, 0.2, 1), emit=sc((1, 0.75, 0.3), 0.5))
        vents.extend([(cx, cy, z + 5.0), (cx + 1.5, cy - 1.0, z + 4.0)])

    def car(x, y, yaw, col, z=0.05):
        """A cab on its four wheels, standing on the road. The live scene's (scene/src/main.js) are built the same."""
        o = (x, y, z)
        for sx in (-1, 1):
            for wy in (-1.35, 1.35):
                lbox(PR, o, yaw, (sx * 0.98, wy, 0), (0.3, 0.72, 0.7), col=DARK, emit=OFF)
                lbox(PR, o, yaw, (sx * 1.14, wy, 0.17), (0.04, 0.36, 0.36), col=(0.35, 0.36, 0.4, 1), emit=OFF)
        lbox(PR, o, yaw, (0, 0, 0.34), (2.0, 4.4, 0.6), taper=(0.92, 0.94), col=c4(col), emit=OFF)
        lbox(PR, o, yaw, (0, -0.3, 0.94), (1.7, 2.3, 0.55), taper=(0.8, 0.75), col=(0.01, 0.02, 0.04, 1), emit=OFF)
        lbox(ST, o, yaw, (0, 2.2, 0.55), (1.6, 0.08, 0.16), col=OFF, emit=sc((1, 0.95, 0.85), 30))
        lbox(ST, o, yaw, (0, -2.2, 0.6), (1.6, 0.08, 0.14), col=OFF, emit=sc((1, 0.03, 0.02), 16))

    # =========================================================================================
    # THE TENEMENTS, north of the Lantern Canal: piled-up flats, washing, tanks, a bathhouse
    # =========================================================================================
    NQ = YL + HC + QW      # the north quay's building line
    bath = (-120.0, NQ, -100.0, NQ + 15)
    # the bathhouse: timber and plaster, a great tiled roof, a chimney breathing steam
    bx0, by0, bx1, by1 = bath
    PR.box(((bx0 + bx1) / 2, (by0 + by1) / 2, 0), (bx1 - bx0, by1 - by0, 7.5), col=(0.34, 0.3, 0.24, 1), emit=OFF)
    solid(bx0, by0, 0, bx1, by1, 7.5)
    for q in range(5):
        PR.box((bx0 + 2 + q * 4, by0 - 0.06, 0), (0.4, 0.3, 7.5), col=WOOD, emit=OFF)
        PR.box((bx0 - 0.06, by0 + 1.5 + q * 3, 0), (0.3, 0.4, 7.5), col=WOOD, emit=OFF)
    ST.obox(((bx0 + bx1) / 2, by0 - 0.05, 5.4), NY, 14, 1.6, 0.05, col=OFF, emit=sc((1, 0.7, 0.35), 4))
    ST.obox((bx0 - 0.05, (by0 + by1) / 2, 5.4), NX, 10, 1.6, 0.05, col=OFF, emit=sc((1, 0.7, 0.35), 4))
    PR.box(((bx0 + bx1) / 2, by0 - 1.3, 3.1), (9, 2.6, 0.35), taper=(1, 0.8), col=TILE[0], emit=OFF)
    for q in range(3):      # the split curtain over the door
        PR.obox(((bx0 + bx1) / 2 + (q - 1) * 2.2, by0 - 0.3, 2.2), NY, 2.0, 1.6, 0.05, col=(0.04, 0.08, 0.3, 1), emit=OFF)
    put_text(ST, "ゆ", False, Vector(((bx0 + bx1) / 2, by0 - 0.33, 2.25)), NY, 1.3, 1.3, sc(NEON["white"], 10))
    tile_roof(bath, 7.5, 2, col=TILE[0])
    sign(SG, Vector((bx1 - 2.5, by0 - 0.62, 5.0)), NX, 1.2, 4.2, PAL_WARM, vert=True, word="サウナ", th=0.25)
    chx, chy = bx0 + 4, by1 - 3
    PR.lathe((chx, chy, 0), [(1.3, 0), (1.0, 24)], n=10, col=(0.5, 0.48, 0.44, 1), emit=OFF)
    for q in (16, 20):
        PR.lathe((chx, chy, q), [(1.2, 0), (1.15, 1.6)], n=10, col=RED, emit=OFF)
    vents.extend([(chx, chy, 24.5)] * 3)
    lantern(ST, (bx0 + 3, by0 - 1.6, 3.0), 0.45)
    lantern(ST, (bx1 - 3, by0 - 1.6, 3.0), 0.45)
    feet.append(bath)

    mx_, my_, mz_ = -124.0, NQ + 23.0, 46.2      # a block that carries the radio mast
    mast = (mx_ - 6.5, my_ - 6.5, mx_ + 6.5, my_ + 6.5)
    rows = [(NQ, NQ + 14, (28, 56), 1.25), (NQ + 15.5, NQ + 31, (44, 80), 0.9), (NQ + 33, NQ + 52, (56, 105), 0.7), (NQ + 54, NQ + 76, (60, 120), 0.6)]
    prev = None
    for ri, (y0, y1, hr, rich) in enumerate(rows):
        for r in lots_in(-300, y0, XG + HC + QW, y1, wx=(10, 16), wy=(40, 40), alley=0.2):
            if hits(r, [bath, mast], 0.5):
                prev = None
                continue
            h = U(*hr)
            if not visible(r, h):
                prev = None
                continue
            if ri == 0 and prev and 3 < r[0] - prev[0][2] < 5:      # a bridge may cross the alley here (below): nothing is hung where it could land
                low = min(max(FH, round(h / FH) * FH), prev[1])
                solid(prev[0][2] - 0.2, r[1] + 4, low * 0.35 - FH / 2, r[0] - 0.04, r[1] + 7.5, low * 0.7 + FH * 1.5)
            top = stack(r, h, PAL_WARM, W_LIFE, K_RES, rich, cap="tile" if rng.random() < 0.12 else None, kinds="ttaasgvxkh")
            if ri == 0 and prev and 3 < r[0] - prev[0][2] < 5 and rng.random() < 0.8:      # a bridge across the alley, with lit windows
                zb = min(top, prev[1]) * U(0.35, 0.7)
                zb = round(zb / FH) * FH
                br = (prev[0][2] - 0.2, r[1] + 4, r[0] + 0.2, r[1] + 7.5)
                B.box(((br[0] + br[2]) / 2, (br[1] + br[3]) / 2, zb), (br[2] - br[0], br[3] - br[1], FH), **wall_attrs(br, WALLS[3][1], lit=0.95, ribbon=1.0, win=0.1))
                ST.box(((br[0] + br[2]) / 2, br[1] - 0.1, zb - 0.15), (br[2] - br[0], 0.14, 0.14), col=OFF, emit=neon(PAL_WARM, 16))
            prev = (r, top) if ri == 0 else None
    # the radio mast on its roof
    B.box((mx_, my_, 0), (13, 13, mz_), **wall_attrs((mx_ - 6.5, my_ - 6.5, mx_ + 6.5, my_ + 6.5), WALLS[3][0]))
    feet.append((mx_ - 6.5, my_ - 6.5, mx_ + 6.5, my_ + 6.5))
    for k in range(4):
        ax, ay = ((-1, -1), (1, -1), (1, 1), (-1, 1))[k]
        bx, by = ((1, -1), (1, 1), (-1, 1), (-1, -1))[k]
        for q in range(4):
            s0, s1 = 3.2 - q * 0.7, 3.2 - (q + 1) * 0.7
            z0_, z1_ = mz_ + q * 3.3, mz_ + (q + 1) * 3.3
            beam(PR, (mx_ + ax * s0, my_ + ay * s0, z0_), (mx_ + ax * s1, my_ + ay * s1, z1_), 0.16, col=RED if q % 2 else (0.7, 0.7, 0.7, 1), emit=OFF)
            beam(PR, (mx_ + ax * s0, my_ + ay * s0, z0_), (mx_ + bx * s1, my_ + by * s1, z1_), 0.1, col=METAL, emit=OFF)
    # a short spike and the one light on the tip of it: the mast stands near the top of the picture, and all of it is in
    PR.box((mx_, my_, mz_ + 13.2), (0.2, 0.2, 1.0), col=METAL, emit=OFF)
    beacons.append((mx_, my_, mz_ + 14.35))
    for q in range(3):
        PR.lathe((mx_ - 1.2 + q * 1.1, my_ - 1.4, mz_ + 8 + q * 1.8), [(0.1, 0), (0.7, 0.25)], n=8, col=(0.6, 0.6, 0.6, 1), emit=OFF)

    # the north quay: stalls facing the water, lanterns, people; and strings of lanterns across
    x = -160.0
    while x < XG - HC - 2:
        if rng.random() < 0.55 and not hits((x - 2, NQ - 3, x + 2, NQ), [bath], 1):
            stall(x, NQ - 1.7, NY)
        x += U(4.5, 8)
    x = -165.0
    while x < XG - HC - 4:
        if rng.random() < 0.72:
            za, zb = U(7, 11), U(7, 11)
            zb = over_signs(False, NQ, x, zb)
            strings.append(lantern_string(HUNG, (x, YL - HC - QW, za), (x, NQ, zb), U(1.2, 2.4), rng.randint(9, 13),
                                          rng.choice([(1, 0.2, 0.03), (1, 0.2, 0.03), (1, 0.45, 0.08), (1, 0.3, 0.5)]), 0.42))
            PR.box((x, YL - HC - QW, 0), (0.2, 0.2, za + 0.2), col=DARK, emit=OFF)
            PR.box((x, NQ, 0), (0.2, 0.2, zb + 0.2), col=DARK, emit=OFF)
        x += U(9, 17)
    # Lamps along both banks, each opposite one on the other, and spaced so that a bridge comes ashore midway between
    # two of them (the shrine's bridge and the lane's are five spaces apart).
    space = (lane_x - shrine_x) / 5
    x = shrine_x - 5.5 * space
    while x < XG + HC - LANDING[0] - 4:      # the north bank runs on over the head of the Grand Canal, as far as the landing in its corner
        lamp(x, YL + HC + 0.9)
        if x < XG - HC - 6:
            lamp(x, YL - HC - 0.9)
        x += space
    lamp(XG - HC - 0.9, YL - HC - 0.9)      # the south bank's last lamp stands on the corner where the canals meet, not short of it
    x = -158.0
    while x < XG - HC - 8:      # sampans along the walls
        if rng.random() < 0.6:
            boat(x, YL + rng.choice((-1, 1)) * (HC - 1.5), -math.pi / 2)
        x += U(9, 16)
    crowd(-170, YL + HC + 1.2, XG - HC, NQ - 0.5, 300)

    # =========================================================================================
    # THE OLD TOWN, inside the bend: a shrine in its grove, a market lane, tiled roofs
    # =========================================================================================
    SQ = YL - HC - QW      # the south quay's building line
    WQ = XG - HC - QW      # the Grand Canal's west quay line
    sx0, sy0, sx1, sy1 = SHRINE
    SL.box(((sx0 + sx1) / 2, (sy0 + sy1) / 2, 0), (sx1 - sx0, sy1 - sy0, 0.06), col=(0.2, 0.2, 0.19, 1), emit=OFF)     # raked gravel
    for bx_, by_, w_, d_ in (((sx0 + sx1) / 2, sy0, sx1 - sx0, 0.6), (sx0, (sy0 + sy1) / 2, 0.6, sy1 - sy0), ((sx0 + sx1) / 2, sy1, sx1 - sx0, 0.6),
                             (sx1, (sy0 + sy1) / 2, 0.6, sy1 - sy0)):
        if by_ == sy1:      # the wall is open where the approach comes in from the canal
            for cx_, ww in ((sx0 + 14.5, 29.0), (sx1 - 14.5, 29.0)):
                PR.box((cx_, by_, 0), (ww, 0.6, 1.7), col=(0.32, 0.3, 0.27, 1), emit=OFF)
                PR.box((cx_, by_, 1.7), (ww, 1.1, 0.35), taper=(1, 0.3), col=TILE[0], emit=OFF)
        else:
            PR.box((bx_, by_, 0), (w_, d_, 1.7), col=(0.32, 0.3, 0.27, 1), emit=OFF)
            PR.box((bx_, by_, 1.7), (w_ + 0.5 if w_ < 1 else w_, d_ + 0.5 if d_ < 1 else d_, 0.35), taper=(0.3, 1) if w_ < 1 else (1, 0.3), col=TILE[0], emit=OFF)
    ax_ = (sx0 + sx1) / 2      # the approach: stone flags, a great gate, a tunnel of small ones
    SL.box((ax_, (sy0 + sy1) / 2 + 6, 0.05), (3.4, sy1 - sy0 - 12, 0.05), col=(0.34, 0.33, 0.31, 1), emit=OFF)
    torii(PR, (ax_, sy1 + 1.0, 0), 0.0, 1.5)
    lantern(ST, (ax_, sy1 + 1.0, 5.1), 1.0, (1, 0.22, 0.04), 11)
    # tall and wide enough to walk through under an umbrella: the lowest beam is at 2.8 m, over a canopy's 2.4, and
    # the posts stand 1.6 m either side of the middle, clear of the rim of one carried half a metre off it. (They
    # were smaller, and every umbrella that went through came up through the beams.)
    for q in range(9):
        torii(PR, (ax_, sy1 - 5 - q * 2.2, 0.05), 0.0, 0.8)
    # The beams are still close over an umbrella: the live layer is told where, to hide its umbrellas there by
    # where they truly are and not by where their holders stand (scene/src/main.js, solid)
    low = [(ax_ - 2.4, sy1 - 5 - 8 * 2.2 - 1.3, ax_ + 2.4, sy1 - 5 + 1.3)]
    # the hall, on a stone step, under a double roof
    hx, hy = ax_, sy0 + 12
    PR.box((hx, hy, 0), (18, 13, 1.0), taper=(0.94, 0.92), col=(0.3, 0.29, 0.27, 1), emit=OFF)
    PR.box((hx, hy, 1.0), (13, 8.5, 4.2), col=(0.3, 0.05, 0.04, 1), emit=OFF)
    ST.obox((hx, hy + 4.3, 3.0), (0, 1), 9, 2.4, 0.05, col=OFF, emit=sc((1, 0.7, 0.35), 5))
    ST.obox((hx - 6.52, hy, 3.0), NX, 5.5, 2.2, 0.05, col=OFF, emit=sc((1, 0.7, 0.35), 4))
    ST.obox((hx, hy - 4.27, 3.0), NY, 9, 2.2, 0.05, col=OFF, emit=sc((1, 0.7, 0.35), 4))
    for q in range(6):
        PR.box((hx - 6.6, hy - 3.6 + q * 1.44, 1.0), (0.3, 0.3, 4.2), col=RED, emit=OFF)
        PR.box((hx - 5.4 + q * 2.16, hy - 4.35, 1.0), (0.3, 0.3, 4.2), col=RED, emit=OFF)
    tile_roof((hx - 6.5, hy - 4.25, hx + 6.5, hy + 4.25), 5.2, 2, col=TILE[0])
    for k in (-1, 1):
        lantern(ST, (hx + k * 4.5, hy - 5.2, 4.6), 0.5, (1, 0.5, 0.15))
    feet.append((hx - 9, hy - 6.5, hx + 9, hy + 6.5))
    # the pagoda: five roofs, a gilt finial
    gx, gy, gw = sx0 + 12, sy0 + 36, 8.5
    PR.box((gx, gy, 0), (gw + 3, gw + 3, 0.8), col=(0.3, 0.29, 0.27, 1), emit=OFF)
    z = 0.8
    for t in range(5):
        k = 1 - t * 0.11
        PR.box((gx, gy, z), (gw * k, gw * k, 3.3), col=(0.34, 0.05, 0.04, 1), emit=OFF)
        ST.obox((gx, gy - gw * k / 2 - 0.03, z + 1.7), NY, gw * k * 0.6, 1.3, 0.05, col=OFF, emit=sc((1, 0.72, 0.36), 5))
        ST.obox((gx - gw * k / 2 - 0.03, gy, z + 1.7), NX, gw * k * 0.6, 1.3, 0.05, col=OFF, emit=sc((1, 0.72, 0.36), 5))
        z += 3.3
        PR.box((gx, gy, z), (gw * k * 1.75, gw * k * 1.75, 0.95), taper=(0.62, 0.62), col=TILE[0], emit=OFF)
        ST.box((gx, gy, z - 0.2), (gw * k * 1.68, gw * k * 1.68, 0.16), col=OFF, emit=sc(NEON["orange"], 8))
        z += 0.95
    PR.box((gx, gy, z), (gw * 0.5, gw * 0.5, 1.6), taper=(0.1, 0.1), col=TILE[0], emit=OFF)
    PR.box((gx, gy, z + 1.2), (0.22, 0.22, 5.0), col=(0.6, 0.45, 0.08, 1), emit=sc((1, 0.7, 0.1), 0.6))
    for q in range(4):
        PR.lathe((gx, gy, z + 2.4 + q * 0.75), [(0.55 - q * 0.08, 0), (0.55 - q * 0.08, 0.14)], n=8, col=(0.6, 0.45, 0.08, 1), emit=sc((1, 0.7, 0.1), 0.6))
    feet.append((gx - 6, gy - 6, gx + 6, gy + 6))
    # the pond: carp-coloured lights under the water, a red bridge the size of a toy
    px_, py_ = sx1 - 14, sy0 + 34
    SL.lathe((px_, py_, 0.02), [(8.2, 0), (8.2, 0.12)], n=18, col=(0.3, 0.29, 0.27, 1), emit=OFF)
    wm_p = MB("Pond", ("col", "emit"))
    wm_p.lathe((px_, py_, 0.1), [(7.4, 0), (7.4, 0.06)], n=18, col=OFF, emit=OFF)
    for q in range(9):
        a_ = U(0, 6.28)
        rr_ = U(1, 6)
        ST.box((px_ + math.cos(a_) * rr_, py_ + math.sin(a_) * rr_, 0.17), (0.9, 0.3, 0.03), yaw=U(0, 3), col=OFF,
               emit=sc(rng.choice([(1, 0.35, 0.05), (1, 0.9, 0.8), (1, 0.15, 0.05)]), 5))
    arch_bridge((px_ - 6.5, py_), (px_ + 6.5, py_), 2.0, 1.2, n=6, folk=1, lamps=False)
    feet.append((px_ - 8.5, py_ - 8.5, px_ + 8.5, py_ + 8.5))
    grove = []
    for q in range(22):      # the grove, and stone lanterns along the flags
        tx, ty = U(sx0 + 3, sx1 - 3), U(sy0 + 3, sy1 - 3)
        if free(tx, ty, 2.5) and abs(tx - ax_) > 4:
            ts, pink = U(1.2, 1.8), rng.random() < 0.82
            tree(tx, ty, 0, ts, pink)
            grove.append((tx, ty, ts, pink))
            feet.append((tx - 1, ty - 1, tx + 1, ty + 1))

    def toro(x, y):
        PR.box((x, y, 0), (0.5, 0.5, 1.3), taper=(0.6, 0.6), col=(0.3, 0.29, 0.27, 1), emit=OFF)
        ST.box((x, y, 1.3), (0.5, 0.5, 0.5), col=OFF, emit=sc((1, 0.7, 0.3), 7))
        PR.box((x, y, 1.8), (0.9, 0.9, 0.4), taper=(0.2, 0.2), col=(0.3, 0.29, 0.27, 1), emit=OFF)

    for q in range(6):
        for k in (-1, 1):
            toro(ax_ + k * 3.0, sy1 - 5 - q * 4.2)
    crowd(sx0 + 4, sy0 + 2, sx1 - 4, sy1 - 2, 60, "shrine")

    # The garden keeps its quiet, but it is not bare. The gravel is raked in lines, and in rings round islands of
    # rock and moss; low lamps stand along the walls and stone lanterns round the pond, where paper ones float; maples
    # are lit from below, and so is the grove. Laid out last here and with dice of its own, so that the rest of the
    # town is built as it was.
    zen = random.Random(21)
    gravel = (0.2, 0.2, 0.19)
    standing = [(p[0], p[1]) for p in idle if sx0 < p[0] < sx1 and sy0 < p[1] < sy1]
    near = lambda x, y, d: any((x - u) ** 2 + (y - v) ** 2 < d * d for u, v in standing)
    y = sy0 + 1.2
    while y < sy1 - 1:
        SL.box(((sx0 + sx1) / 2, y, 0.06), (sx1 - sx0 - 1.2, 0.38, 0.012), col=c4(gravel, 1.22), emit=OFF)
        y += 0.95

    def uplight(x, y, c, k=12):
        ST.box((x, y, 0.07), (0.3, 0.3, 0.1), col=OFF, emit=sc(c, k))

    # What stands in the garden hides the ground behind it from where the town is looked at: a thing h high, as far
    # beyond itself as h times the lean of the view. Each: the rectangle it covers from above, and from what height
    # to what height it does. (Roofs and crowns are wider than the feet they stand on.)
    lean = (VDIR.x / -VDIR.z, VDIR.y / -VDIR.z)
    hides = [(hx - 9, hy - 6.5, hx + 9, hy + 6.5, 0, 1.0), (hx - 8.2, hy - 5.5, hx + 8.2, hy + 5.5, 1.0, 6.1), (hx - 6.3, hy - 4.3, hx + 6.3, hy + 4.3, 6.1, 11.6),
             (px_ - 6.5, py_ - 1.2, px_ + 6.5, py_ + 1.2, 0, 3.4), (ax_ - 1.6, sy1 - 22.9, ax_ + 1.6, sy1 - 4.7, 0, 2.6),
             (sx0 - 0.55, sy0, sx0 + 0.55, sy1, 0, 2.05), (sx0, sy0 - 0.55, sx1, sy0 + 0.55, 0, 2.05)]
    hides += [(gx - 7.44 * (1 - t * 0.11), gy - 7.44 * (1 - t * 0.11), gx + 7.44 * (1 - t * 0.11), gy + 7.44 * (1 - t * 0.11), 4.25 * t, 5.05 + 4.25 * t) for t in range(5)]
    hides += [(tx - 2.15 * ts, ty - 2.15 * ts, tx + 2.15 * ts, ty + 2.15 * ts, 1.1 * ts, 4.75 * ts) for tx, ty, ts, pink in grove]

    def hidden(x, y, things):
        """How far the ground here is from ground that one of these things hides."""
        best = 1e9
        for x0, y0, x1, y1, h0, h1 in things:
            steps = int((h1 - h0) / 0.5) + 1
            for q in range(steps + 1):
                u, v = x - (h0 + (h1 - h0) * q / steps) * lean[0], y - (h0 + (h1 - h0) * q / steps) * lean[1]
                best = min(best, math.hypot(max(x0 - u, 0, u - x1), max(y0 - v, 0, v - y1)))
        return best

    def clear_at(x, y):
        """How wide a ring could be raked round here and be seen whole: clear on the ground of wall, hall, pond, path
        and tree, not hidden behind any of them, and inside the picture."""
        clear = min(x - sx0, sx1 - x, y - sy0, sy1 - y) - 2.0
        clear = min(clear, math.hypot(x - px_, y - py_) - 10.3, abs(x - ax_) - 3.7, hidden(x, y, hides) - 0.6)
        for f in feet:
            clear = min(clear, math.hypot(max(f[0] - x, 0, x - f[2]), max(f[1] - y, 0, y - f[3])) - 1.0)
        for tx, ty, ts, pink in grove:
            clear = min(clear, math.hypot(x - tx, y - ty) - 0.7)
        sx, sy = scr(x, y)
        return min(clear, WM / 2 - 1 - abs(sx), (HM / 2 - 1 - abs(sy)) / math.hypot(UP.x, UP.y))

    isles, raked = [], []
    for _ in range(600):
        x, y, r = zen.uniform(sx0 + 4, sx1 - 4), zen.uniform(sy0 + 4, sy1 - 4), zen.uniform(1.0, 1.5)
        # An island goes where there is clear gravel round it, in sight, for two rings at the least, and its rings are
        # raked as far as that gravel goes and no further. The garden is close planted, so they are small islands.
        if len(isles) == 4 or near(x, y, r + 1) or any((x - u) ** 2 + (y - v) ** 2 < 12 ** 2 for u, v in isles) or clear_at(x, y) < r + 1.15:
            continue
        reach = min(r + 1.9, clear_at(x, y))
        isles.append((x, y))
        raked.append((x, y, reach))
        for q in range(4):       # the widest laid first
            if reach - q * 0.45 > r + 0.25:
                SL.lathe((x, y, 0.072 + q * 0.004), [(reach - q * 0.45, 0), (reach - q * 0.45, 0.004)], n=28, col=c4(gravel, 0.8 if q % 2 else 1.32), emit=OFF)
        PR.lathe((x, y, 0.09), [(r, 0), (r * 0.8, 0.22)], n=10, col=(0.07, 0.16, 0.07, 1), emit=OFF)
        for q in range(zen.randint(2, 3)):
            a_, d_, w_ = zen.uniform(0, 6.28), zen.uniform(0, r * 0.45), zen.uniform(0.7, 1.5) * r / 2
            PR.box((x + math.cos(a_) * d_, y + math.sin(a_) * d_, 0.2), (w_, w_ * zen.uniform(0.6, 0.9), w_ * zen.uniform(0.7, 1.5)), zen.uniform(0, 3),
                   taper=(0.55, 0.6), col=(0.16, 0.16, 0.17, 1), emit=OFF)
        feet.append((x - r, y - r, x + r, y + r))
    maples = 0
    for _ in range(80):
        x, y, s_ = zen.uniform(sx0 + 4, sx1 - 4), zen.uniform(sy0 + 4, sy1 - 4), zen.uniform(1.1, 1.6)
        if maples == 6 or not free(x, y, 2.6) or abs(x - ax_) < 5 or near(x, y, 1.6) or any(
                math.hypot(x - u, y - v) < w + 1.3 or hidden(u, v, [(x - 2.05 * s_, y - 2.05 * s_, x + 2.05 * s_, y + 2.05 * s_, 1.05 * s_, 4.35 * s_)]) < w + 0.6
                for u, v, w in raked):
            continue
        maples += 1
        PR.box((x, y, 0), (0.3 * s_, 0.3 * s_, 1.8 * s_), col=WOOD, emit=OFF)
        for q in range(4):
            blob(PR, (x + zen.uniform(-0.9, 0.9) * s_, y + zen.uniform(-0.9, 0.9) * s_, (2.5 + zen.uniform(-0.3, 0.7)) * s_), zen.uniform(0.75, 1.15) * s_,
                 col=c4(zen.choice([(0.6, 0.12, 0.03), (0.75, 0.25, 0.04), (0.5, 0.07, 0.05)])), emit=sc((1, 0.3, 0.05), 0.3))
        uplight(x + 0.9 * s_, y - 0.9 * s_, (1, 0.55, 0.25))
        feet.append((x - 1, y - 1, x + 1, y + 1))
    for tx, ty, ts, pink in grove:
        uplight(tx + 0.8 * ts, ty - 0.8 * ts, (1, 0.5, 0.62) if pink else (0.55, 1, 0.6), 10)
    for q in range(6):           # stone lanterns round the pond, clear of the bridge's two ends
        a_ = 6.2832 * (q + 0.5) / 6
        toro(px_ + math.cos(a_) * 9.5, py_ + math.sin(a_) * 9.5)
    for q in range(7):           # and paper ones afloat on it
        a_, d_ = zen.uniform(0, 6.28), zen.uniform(1.5, 6.0)
        if abs(math.sin(a_) * d_) > 1.7:
            PR.box((px_ + math.cos(a_) * d_, py_ + math.sin(a_) * d_, 0.16), (0.56, 0.56, 0.05), col=WOOD, emit=OFF)
            ST.box((px_ + math.cos(a_) * d_, py_ + math.sin(a_) * d_, 0.21), (0.42, 0.42, 0.36), zen.uniform(0, 1.5), col=OFF, emit=sc((1, 0.6, 0.25), 6))
    for q in range(int((sx1 - sx0 - 6) / 6.5) + 1):      # low lamps inside the walls
        for x, y in ((sx0 + 3 + q * 6.5, sy0 + 1.5), (sx0 + 3 + q * 6.5, sy1 - 1.5), (sx0 + 1.5, sy0 + 3 + q * 6.5), (sx1 - 1.5, sy0 + 3 + q * 6.5)):
            if y < sy1 - 1 and free(x, y, 0.4) and abs(x - ax_) > 4:
                PR.box((x, y, 0), (0.22, 0.22, 0.7), col=DARK, emit=OFF)
                ST.box((x, y, 0.7), (0.34, 0.34, 0.3), col=OFF, emit=sc((1, 0.62, 0.28), 7))
                PR.box((x, y, 1.0), (0.5, 0.5, 0.08), col=DARK, emit=OFF)
    print("  garden:", len(raked), "islands; rings out to (m), at (px):", [(round(w, 1), round(PANO_W / 2 + scr(u, v)[0] * PPM), round(PANO_H / 2 - scr(u, v)[1] * PPM)) for u, v, w in raked])
    garden = dict(r=list(SHRINE), blossoms=[[round(v, 2) for v in (tx, ty, ts)] for tx, ty, ts, pink in grove if pink])

    # the market lane: shophouses on the far side, stalls and awnings on the near, strings of light between
    SL.box(((LANE[0] + LANE[1]) / 2, (SQ - 140) / 2, 0.0), (LANE[1] - LANE[0], SQ + 140, 0.05), col=(0.12, 0.1, 0.09, 1), emit=OFF)
    hall_r = (LANE[1], -4.0, LANE[1] + 13, 12.0)      # the noodle hall, with its bowl on the roof
    for r in lots_in(LANE[1], -140, LANE[1] + 12, SQ, wx=(12, 12), wy=(7, 11), alley=0.06):
        if hits(r, [hall_r], 0.4) or hits(r, [OPEN[3]], 0.2):
            continue
        h = min(sight_cap(r), U(9, 16))
        if visible(r, h):
            stack(r, h, PAL_WARM, W_FOOD, K_OLD, 1.4, cap="tile" if rng.random() < 0.7 else None, kinds="tagkph")
    hx0, hy0, hx1, hy1 = hall_r
    hz = 2 * FH
    B.box(((hx0 + hx1) / 2, (hy0 + hy1) / 2, 0), (hx1 - hx0, hy1 - hy0, hz), **wall_attrs(hall_r, WALLS[5][1], lit=0.9, win=0.1))
    PR.box(((hx0 + hx1) / 2, (hy0 + hy1) / 2, hz), (hx1 - hx0 + 1.5, hy1 - hy0 + 1.5, 0.5), col=TILE[2], emit=OFF)
    sign(SG, Vector((hx0 - 0.3, (hy0 + hy1) / 2, 4.9)), NX, 11, 2.6, PAL_WARM, vert=False, word="らーめん", th=0.3, bright=1.2)
    ST.obox((hx0 - 0.05, (hy0 + hy1) / 2, 1.5), NX, 12, 2.3, 0.06, col=OFF, emit=sc((1, 0.72, 0.4), 6))
    for q in range(5):
        PR.obox((hx0 - 0.4, hy0 + 1.6 + q * 3.2, 2.5), NX, 2.6, 1.2, 0.05, col=(0.5, 0.05, 0.05, 1) if q % 2 else (0.05, 0.08, 0.3, 1), emit=OFF)
    noodle_bowl((hx0 + hx1) / 2, (hy0 + hy1) / 2, hz + 0.5)
    feet.append(hall_r)
    y = -128.0
    while y < SQ - 3:      # the near side: a row of stalls with their backs to us
        if not (AV[0] - 2 < y < AV[1] + 2) and rng.random() < 0.8:
            stall(LANE[0] - 1.4, y, (1, 0))
        y += U(4.2, 6.5)
    y = -126.0
    while y < SQ - 4:
        if not (AV[0] - 3 < y < AV[1] + 3):
            zl, zr = U(5.5, 7), U(5.5, 7)
            strings.append(lantern_string(HUNG, (LANE[0] - 0.4, y, zl), (LANE[1] + 0.2, y, over_signs(True, LANE[1], y, zr)), 0.7, rng.randint(5, 7),
                                          rng.choice([(1, 0.2, 0.03), (1, 0.45, 0.08), (1, 0.75, 0.5), (0.3, 0.9, 1.0), (1, 0.3, 0.6)]), 0.3))
            PR.box((LANE[0] - 0.4, y, 0), (0.16, 0.16, 7), col=DARK, emit=OFF)
        y += U(6, 11)
    crowd(LANE[0] + 0.6, -128, LANE[1] - 0.4, SQ, 260)

    # the lanes of old houses that fill the rest; they climb, away from the water, into walk-ups
    skip = [(sx0 - 2.5, sy0 - 2.5, sx1 + 2.5, sy1 + 5), (LANE[0] - 4.0, -140, LANE[1] + 12.6, SQ), OPEN[3]]
    for zone in ((-300, -300, LANE[0] - 4.6, SQ), (LANE[1] + 13.2, -300, WQ, SQ), (LANE[0] - 4.6, -300, LANE[1] + 13.2, -140.6)):
        for r in lots_in(*zone, wx=(7, 11), wy=(7, 11), gap=0.7, alley=0.16):
            if hits(r, skip, 0.2):
                continue
            cap = sight_cap(r, lo=4.4, k=0.55)
            h = min(cap, 34.0) * U(0.78, 1.0)
            if not visible(r, h):
                continue
            if h < 9.6:
                machiya(r, 1 if h < 6.4 else 2)
            else:
                stack(r, h, PAL_WARM, W_LIFE, K_OLD, 1.0, cap="tile" if rng.random() < 0.55 else None, kinds="ttagkphs")
    # the south and west quays: stalls, lamps, people, a few boats
    x = -160.0
    while x < WQ - 4:
        if rng.random() < 0.4 and abs(x - ax_) > 6 and abs(x - (LANE[0] + LANE[1]) / 2) > 7:
            stall(x, SQ + 1.7, (0, 1))
        x += U(5, 9)
    crowd(-170, SQ + 0.5, WQ, YL - HC - 1.2, 240)
    # The Grand Canal's lamps: opposite each other as well, the old bridge midway between two pairs of them and the
    # avenue's (ten spaces down) between two more. None in the avenue's roadway.
    old_y, space = SPANS["grand"][0][1], (SPANS["grand"][0][1] - (AV[0] + AV[1]) / 2) / 10
    y = old_y - 12.5 * space
    while y < YL + HC - LANDING[0] - 4:      # the east bank runs on to the landing at the head of the canal
        if not AV[0] + 3 < y < AV[1] - 3:
            if y < SQ:
                lamp(XG - HC - 0.9, y, (1, 0.75, 0.45))
            lamp(XG + HC + 0.9, y, (1, 0.4, 0.75))
        y += space
    crowd(WQ + 0.5, -130, XG - HC - 1.2, SQ, 200)
    for y in (-118, -60, -22, 44):
        boat(XG - HC + 1.5, y + U(-3, 3), 0.0)

    # =========================================================================================
    # THE PLEASURE QUARTER, east of the Grand Canal: halls, hotels, a screen, the festival square
    # =========================================================================================
    EQ = XG + HC + QW      # the east quay's building line
    # the song tower: every floor its own colour and its own sign
    r = (EQ, 62.0, EQ + 14, 84.0)
    z = 0.0
    for q in range(11):
        col_ = rng.choice([(0.5, 0.06, 0.25), (0.06, 0.3, 0.45), (0.5, 0.35, 0.05), (0.3, 0.08, 0.45), (0.07, 0.35, 0.2)])
        B.box(((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, z), (r[2] - r[0], r[3] - r[1], FH), **wall_attrs(r, col_, lit=0.9, ribbon=1.0, win=rng.choice([0.7, 0.85, 0.55, 0.1])))
        if q > 0:
            # every sign over whole panes of its floor's glass (see `flush` in decorate)
            bw_ = (r[3] - r[1]) / 7
            u_, w_ = U(5, 17), U(5, 9)
            nb_ = max(2, round(w_ / bw_))
            b0_ = min(max(round((u_ - w_ / 2) / bw_), 0), 7 - nb_)
            wsign((r[0] - 0.2, r[1] + (b0_ + nb_ / 2) * bw_ - 0.2, z + FH / 2 + 0.2), NX, nb_ * bw_ - 0.3, FH * 0.8, PAL_COOL + PAL_WARM, W_FUN, vert=False, was=(w_, FH * 0.8), th=0.24)
            ST.box(((r[0] + r[2]) / 2, r[1] - 0.12, z + 0.1), (r[2] - r[0], 0.14, 0.14), col=OFF, emit=neon(PAL_WARM + PAL_COOL, 14))
        z += FH
    # down the second bay, eight storeys of it: over whole panes too
    sign(SG, Vector((r[0] + 5.25 - 0.3, r[1] - 0.3, 6 * FH + 0.3)), NY, 3.1, 8 * FH - 0.4, PAL_WARM, vert=True, word="カラオケ", th=0.4, bright=1.2)
    ST.obox((r[0] - 0.05, (r[1] + r[3]) / 2, 1.5), NX, 18, 2.3, 0.06, col=OFF, emit=sc((1, 0.45, 0.7), 6))
    roof(r, z, (0.3, 0.08, 0.3), 1.2, "ppkkxg")
    feet.append(r)
    # the arcade palace: a low hall under marquee bulbs, with the lucky cat on its roof. A hall has no windows: its two
    # faces are plain wall, and the one that is seen is all sign between the rows of bulbs, the word in tubes on a dark
    # board. (The sign it had there was smaller, and lay over windows; the dice still roll for it.)
    r = (EQ, 36.0, EQ + 20, 60.0)
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    B.box((cx, cy, 0), (20, 24, 15.5), **wall_attrs(r, (0.45, 0.05, 0.3), lit=0.0, blind=(16.5, 16.5)))
    PR.box((cx, cy, 15.5), (21, 25, 0.8), col=(0.6, 0.45, 0.05, 1), emit=OFF)
    sign(NOSG, Vector((r[0] - 0.3, cy, 10.2)), NX, 21, 7.5, PAL_WARM, vert=False, word="ARCADE", th=0.4, bright=1.3)
    board = (Vector((r[0] - 0.3, cy, 10.35)), Vector((NX[0], NX[1], 0)), Vector((0, -1, 0)), SG["signA"])
    p_, n_, r_, mb_ = board
    yel, pnk = NEON["yellow"], NEON["pink"]
    SG["halo_signA"].obox(p_ + n_ * 1.3, NX, 24, 8.5, 0.02, col=OFF, emit=sc(yel, 28.0 * 1.3))
    mb_.obox(p_, NX, 24, 8.5, 0.4, col=(0.003, 0.003, 0.004, 1), emit=sc(pnk, 0.05))      # darker than most: its own light is all it has before it
    put_text(mb_, "ARCADE", False, p_ + r_ * 0.25 - Z * 0.25 - n_ * 0.03, NX, 21, 6.6, sc(pnk, 9))      # the tubes' shadow, in pink
    put_text(mb_, "ARCADE", False, p_, NX, 21, 6.6, sc(yel, 34))
    for inset, cc in ((0.0, pnk), (0.5, yel)):      # two borders of tube, one inside the other
        for sx in (-1, 1):
            mb_.obox(p_ + n_ * 0.03 + r_ * sx * (12 - inset - 0.08), NX, 0.16, 8.5 - 2 * inset, 0.05, col=OFF, emit=sc(cc, 26))
            mb_.obox(p_ + n_ * 0.03 + Z * sx * (4.25 - inset - 0.08), NX, 24 - 2 * inset, 0.16, 0.05, col=OFF, emit=sc(cc, 26))
    sign(SG, Vector((cx, r[1] - 0.3, 10.2)), NY, 17, 7.5, PAL_COOL, vert=False, word="ゲーム", th=0.4, bright=1.3)
    for zz in (5.6, 14.9):
        bulbs((r[0] - 0.35, r[1], zz), (r[0] - 0.35, r[3], zz), 26)
        bulbs((r[0], r[1] - 0.35, zz), (r[2], r[1] - 0.35, zz), 22)
    ST.obox((r[0] - 0.05, cy, 2.4), NX, 20, 4.0, 0.06, col=OFF, emit=sc((1, 0.8, 0.45), 6))
    ST.obox((cx, r[1] - 0.05, 2.4), NY, 16, 4.0, 0.06, col=OFF, emit=sc((1, 0.8, 0.45), 6))
    PR.box((r[0] - 1.6, cy, 4.9), (3.2, 10, 0.4), col=(0.6, 0.45, 0.05, 1), emit=OFF)
    lucky_cat(cx + 1, cy + 1, 16.3)
    feet.append(r)
    # the hotel: pink, with a light under every floor
    r = (EQ, 14.0, EQ + 12, 34.0)
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    for q in range(12):
        B.box((cx, cy, q * FH), (12, 20, FH), **wall_attrs(r, (0.4, 0.1, 0.22) if q % 2 else (0.5, 0.16, 0.3), lit=0.55, win=0.7))
        if q:
            ST.box((cx, r[1] - 0.12, q * FH - 0.1), (12, 0.14, 0.14), col=OFF, emit=sc(NEON["pink"], 14))
            ST.box((r[0] - 0.12, cy, q * FH - 0.1), (0.14, 20, 0.14), col=OFF, emit=sc(NEON["pink"], 14))
    # the hotel's two signs: one bay by six storeys, three bays by two; over whole windows (see `flush` in decorate)
    sign(SG, Vector((r[0] - 0.3, r[1] + 5.0 - 0.3, 7 * FH + 0.3)), NX, 20 / 6 - 0.5, 6 * FH - 0.4, ["pink"], vert=True, word="ホテル", th=0.4, bright=1.3)
    sign(SG, Vector((r[0] + 7.5 - 0.3, r[1] - 0.3, 10 * FH + 0.3)), NY, 8.5, 2 * FH - 0.5, ["purple", "pink"], vert=False, word="ゆめ", th=0.4, bright=1.2)
    ST.obox((r[0] - 0.05, cy, 1.5), NX, 8, 2.4, 0.06, col=OFF, emit=sc((1, 0.5, 0.75), 6))
    roof(r, 12 * FH, (0.4, 0.1, 0.22), 1.2, "pgkgp")
    feet.append(r)
    # the picture house: a black box wearing one enormous screen. The wall under the screen has no windows. Its other
    # wall looks into the alley by the bars, and past their end onto the street: that one has its windows lit like any
    # alley wall's (look.py), and a lamp on it at the alley's mouth, or it is a black slab in the middle of the lights.
    r = (EQ, -10.0, EQ + 16, 12.0)
    cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    B.box((cx, cy, 0), (16, 22, 21), **wall_attrs(r, (0.03, 0.03, 0.05), lit=0.55, blind=(23.1, 0.0), alley=(0.0, 30.0, 0.0, 2.0)))
    PR.box((r[2] - 2.0, r[1] - 0.35, 3.55), (0.08, 0.7, 0.08), col=DARK, emit=OFF)
    lantern(ST, (r[2] - 2.0, r[1] - 0.7, 3.55), 0.3, (1, 0.62, 0.3), 16)
    screen((r[0] - 0.3, cy, 13.2), NX, 19, 12)
    for zz in (5.8, 20.4):
        bulbs((r[0] - 0.35, r[1], zz), (r[0] - 0.35, r[3], zz), 24, ((1, 0.85, 0.5),))
    # (it had a sign on this wall once, which faced the bars next door a step away and was never seen; the dice still
    # roll for it, and nothing is hung: the screen is all the sign this house needs)
    sign(NOSG, Vector((cx, r[1] - 0.3, 13)), NY, 12, 9, PAL_COOL, vert=False, word="夢", th=0.4, bright=1.2)
    ST.obox((r[0] - 0.05, cy, 2.4), NX, 18, 4.0, 0.06, col=OFF, emit=sc((0.6, 0.9, 1.0), 5))
    PR.box((r[0] - 1.6, cy, 4.9), (3.2, 14, 0.4), col=DARK, emit=OFF)
    roof(r, 21, (0.05, 0.05, 0.08), 1.0, "aaxvk")
    feet.append(r)
    # bars, one on top of another
    stack((EQ, -30.0, EQ + 12, -12.0), 30, PAL_WARM + PAL_COOL, W_FUN, K_ENT, 1.5, kinds="ppkgx")
    # behind them, taller, the signs you read over the roofs
    # One of these lots is where the exchange's first glass tower stands (THE EXCHANGE, below): both were built there
    # once, one inside the other, and the one's ledges came out through the other's signs. The lot is left unbuilt.
    # (And the tower stops short of the lot behind it, whose house overhangs its own lot by most of a metre: at 18 m
    # deep the tower's back stood two and a half metres inside that house, its ledge coming up through the roof.)
    TOWER = (79.0, AV[1], 96.0, AV[1] + 14)
    for r in lots_in(EQ + 22, -30, 97, 96, wx=(13, 18), wy=(13, 20), alley=0.15) + lots_in(77, -81, 97, -34, wx=(20, 20), wy=(14, 18)):
        h = U(44, 86) if r[0] > EQ + 21.5 and r[1] > -31 else U(34, 60)
        if visible(r, h):
            under = max(0.0, min(r[2], TOWER[2]) - max(r[0], TOWER[0])) * max(0.0, min(r[3], TOWER[3]) - max(r[1], TOWER[1]))
            build_it = lambda: stack(r, h, PAL_COOL + PAL_WARM, W_FUN, K_ENT, 1.2, kinds="xaakpv")
            if under > 0.5 * (r[2] - r[0]) * (r[3] - r[1]):
                unbuilt(build_it)
            else:
                build_it()

    # the festival square by the water: a drum tower, a ring of dancers, two koi of light overhead
    wx0, wy0, wx1, wy1 = SQUARE
    for i in range(int((wx1 - wx0) / 4)):
        for j in range(int((wy1 - wy0) / 4)):
            SL.box((wx0 + 2 + i * 4, wy0 + 2 + j * 4, 0.0), (4, 4, 0.05), col=(0.22, 0.07, 0.16, 1) if (i + j) % 2 else (0.07, 0.08, 0.12, 1), emit=OFF)
    ycx, ycy = 53.0, -58.0
    white = (0.72, 0.7, 0.66, 1)
    PR.box((ycx, ycy, 0), (7.0, 7.0, 3.0), col=WOOD, emit=OFF)
    for q in range(8):      # the red and white cloth round the stage
        PR.obox((ycx - 3.53, ycy - 3.06 + q * 0.875, 1.5), NX, 0.875, 2.7, 0.06, col=RED if q % 2 else white, emit=OFF)
        PR.obox((ycx - 3.06 + q * 0.875, ycy - 3.53, 1.5), NY, 0.875, 2.7, 0.06, col=RED if q % 2 else white, emit=OFF)
    PR.box((ycx, ycy, 3.0), (7.6, 7.6, 0.3), col=(0.3, 0.2, 0.12, 1), emit=OFF)
    for k in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        PR.box((ycx + k[0] * 3.6, ycy + k[1] * 3.6, 3.3), (0.22, 0.22, 1.1), col=RED, emit=OFF)
        PR.box((ycx + k[0] * 2.1, ycy + k[1] * 2.1, 3.3), (0.32, 0.32, 4.5), col=RED, emit=OFF)
        lantern(ST, (ycx + k[0] * 3.6, ycy + k[1] * 3.6, 4.9), 0.4, (1, 0.25, 0.04))
    for a_, b_ in (((-3.6, -3.6), (3.6, -3.6)), ((-3.6, -3.6), (-3.6, 3.6)), ((3.6, 3.6), (3.6, -3.6)), ((3.6, 3.6), (-3.6, 3.6))):
        beam(PR, (ycx + a_[0], ycy + a_[1], 4.3), (ycx + b_[0], ycy + b_[1], 4.3), 0.16, col=RED, emit=OFF)
    PR.lathe((ycx, ycy, 3.3), [(1.2, 0), (1.2, 0.5)], n=8, col=WOOD, emit=OFF)                  # the drum on its stand
    PR.lathe((ycx, ycy, 3.8), [(0.85, 0), (1.05, 0.6), (0.85, 1.2)], n=12, col=(0.35, 0.06, 0.04, 1), emit=OFF)
    PR.lathe((ycx, ycy, 5.0), [(0.82, 0), (0.82, 0.05)], n=12, col=(0.75, 0.7, 0.58, 1), emit=OFF)
    person(ycx - 1.5, ycy - 0.4, 3.3, "happi")
    person(ycx + 0.5, ycy - 1.6, 3.3, "happi")
    tile_roof((ycx - 2.5, ycy - 2.5, ycx + 2.5, ycy + 2.5), 7.8, 1, col=TILE[2])
    lantern(ST, (ycx, ycy, 10.9), 0.75, (1, 0.25, 0.04), 12)
    for i in range(8):      # strings of lanterns out to a ring of poles
        a = 6.2832 * (i + 0.5) / 8
        px_, py_ = ycx + math.cos(a) * 17, ycy + math.sin(a) * 17
        PR.box((px_, py_, 0), (0.2, 0.2, 6.2), col=DARK, emit=OFF)
        strings.append(lantern_string(HUNG, (ycx, ycy, 9.9), (px_, py_, 6.0), 1.4, 9, ((1, 0.2, 0.03), (1, 0.45, 0.08), (1, 0.75, 0.5), (1, 0.3, 0.55))[i % 4], 0.4))
    # the dance goes round: live in the scene (scene.json, "dance"), standing in the stills
    rings = ((6.6, 22), (9.2, 30))
    for rr_, nn in rings:
        for i in range(nn):
            a = 6.2832 * (i + U(-0.2, 0.2)) / nn
            person(ycx + math.cos(a) * rr_, ycy + math.sin(a) * rr_, 0.16, "shrine", live=False)
    for i in range(36):      # the ring the projectors stand on
        a0, a1 = 6.2832 * i / 36, 6.2832 * (i + 1) / 36
        beam(ST, (ycx + math.cos(a0) * 12, ycy + math.sin(a0) * 12, 0.1), (ycx + math.cos(a1) * 12, ycy + math.sin(a1) * 12, 0.1), 0.2, col=OFF, emit=sc(NEON["cyan"], 10))
    kz, KR = 16.5, 8.5
    for i in range(4):
        a = 6.2832 * (i + 0.5) / 4
        px_, py_ = ycx + math.cos(a) * 12, ycy + math.sin(a) * 12
        PR.box((px_, py_, 0), (0.7, 0.7, 1.4), taper=(0.6, 0.6), col=DARK, emit=OFF)
        ST.box((px_, py_, 1.4), (0.4, 0.4, 0.12), col=OFF, emit=sc(NEON["cyan"], 30))
        beam(ST, (px_, py_, 1.5), (ycx + math.cos(a) * KR, ycy + math.sin(a) * KR, kz - 1.5), 0.07, col=OFF, emit=sc(NEON["cyan"], 2.2))

    koi = dict(c=[ycx, ycy], r=KR, z=kz, parts=[], fish=[])

    def holo_koi(a0, body, patch):
        """A koi of light bent round the ring: fat in the shoulder, a fan for a tail. It stands so in the stills; the
        live scene has it swim round the tower (scene.json, "koi"), and is told its shape laid out straight: for each
        piece how far out from the ring, how far back from the nose and how far up, its sizes, and whether it is
        body 0, patch 1 or eye 2."""
        at = lambda a, r_, zz: Vector((ycx + math.cos(a) * r_, ycy + math.sin(a) * r_, zz))
        prof = ((0.0, 1.0), (0.1, 1.9), (0.28, 2.5), (0.5, 2.1), (0.78, 1.1), (1.0, 0.5))
        N, da, parts = 18, 0.95 / KR, []

        def note(out, back, up, size, what):
            parts.append([round(v, 3) for v in (out, -back * 0.95, up, *size)] + [what])

        for i in range(N):
            t = i / (N - 1)
            j = max(q for q in range(len(prof) - 1) if prof[q][0] <= t)
            w = prof[j][1] + (prof[j + 1][1] - prof[j][1]) * (t - prof[j][0]) / (prof[j + 1][0] - prof[j][0])
            a = a0 - i * da
            rr_ = KR + math.sin(t * 7.0) * 0.55 * t          # the body swims
            zc = kz + math.sin(t * 4.0 + a0) * 0.4
            p = at(a, rr_, zc - w * 0.3)
            mark = t < 0.07 or 0.2 < t < 0.36 or 0.5 < t < 0.64 or 0.8 < t < 0.9
            STILL.box((p.x, p.y, p.z), (w, 1.15, w * 0.6), yaw=a, col=OFF, emit=sc(patch if mark else body, 11 if mark else 7))
            note(0, i, -w * 0.3, (w, 1.15, w * 0.6), int(mark))
            if 0.3 < t < 0.5:        # the back fin
                STILL.box((p.x, p.y, zc + w * 0.3), (0.16, 1.15, 0.6), yaw=a, col=OFF, emit=sc(patch, 11))
                note(0, i, w * 0.3, (0.16, 1.15, 0.6), 1)
            if i == 1:               # eyes
                for k in (-1, 1):
                    q_ = at(a, rr_ + k * w * 0.46, zc)
                    STILL.box((q_.x, q_.y, q_.z), (0.4, 0.4, 0.4), yaw=a, col=DARK, emit=OFF)
                    note(k * w * 0.46, i, 0, (0.4, 0.4, 0.4), 2)
            if i == 5:               # the side fins
                for k in (-1, 1):
                    beam(STILL, at(a, rr_ + k * w * 0.42, zc - 0.3), at(a - da * 2.6, rr_ + k * (w * 0.5 + 1.7), zc - 0.8), 0.42, col=OFF, emit=sc(patch, 11))
                    for f in (1 / 6, 3 / 6, 5 / 6):
                        note(k * (w * 0.42 + f * (w * 0.08 + 1.7)), i + 2.6 * f, -0.51 - 0.5 * f, (0.75, 0.95, 0.42), 1)
        for k in (-1, 0, 1):         # the tail
            beam(STILL, at(a, rr_, zc), at(a - da * 3.4, rr_ + k * 1.7, zc + 0.3 - abs(k) * 0.2), 0.5, col=OFF, emit=sc(patch if k else body, 11 if k else 7))
            for f in (1 / 6, 3 / 6, 5 / 6):
                note(k * 1.7 * f, N - 1 + 3.4 * f, (0.3 - abs(k) * 0.2) * f - 0.25, (0.7, 1.25, 0.5), 1 if k else 0)
        koi["parts"] = parts
        koi["fish"].append(dict(a=a0, body=list(body), patch=list(patch)))

    holo_koi(0.9, (1, 0.82, 0.7), (1, 0.22, 0.03))
    holo_koi(0.9 + math.pi, (0.08, 0.75, 1.0), (0.45, 0.2, 1.0))
    feet.append((ycx - 10.5, ycy - 10.5, ycx + 10.5, ycy + 10.5))
    for q in range(4):
        stall(wx0 + 6 + q * 6, wy1 - 3, NY)
    for q in range(5):
        tree(wx1 - 3, wy0 + 6 + q * 8, 0, 1.3, True)
    crowd(wx0 + 1, wy0 + 1, wx1 - 1, wy1 - 1, 170)
    # The east quay's people, and then its stalls: the dice were always thrown in that order, and still are. But nobody
    # is left standing where a stall has gone up. So the crowd's dice are thrown with nobody placed, the stalls are put
    # up, and then the crowd is placed with the same dice over again, but for whoever they would put in a stall.
    dice, first = rng.getstate(), len(feet)
    nobody(crowd, XG + HC + 1.2, -30, EQ - 0.4, YL + HC, 260)
    for y in range(-26, 84, 9):
        if rng.random() < 0.6:
            stall(EQ - 1.9, y + U(-1, 1), NX)
    after, shut = rng.getstate(), feet[first:]
    del feet[first:]
    rng.setstate(dice)
    crowd(XG + HC + 1.2, -30, EQ - 0.4, YL + HC, 260, shut=shut)
    feet.extend(shut)
    rng.setstate(after)

    # =========================================================================================
    # THE EXCHANGE, along the avenue: glass, cold light, a forecourt with a fountain
    # =========================================================================================
    megatower((100.0, AV[1], 126.0, AV[1] + 26), 0, "電夢幻光", 0, NEON["cyan"])
    megatower((160.0, AV[1], 186.0, AV[1] + 26), 1, "龍魂雷風", 2, NEON["blue"])
    glass_tower(TOWER, 62, 3, logo="電")
    glass_tower((131.0, PLAZA[3] + 2, 155.0, PLAZA[3] + 24), 96, 2, logo="光")
    glass_tower((129.0, PLAZA[3] + 28, 157.0, PLAZA[3] + 56), 150, 0, logo=None)
    glass_tower((190.0, AV[1], 212.0, AV[1] + 22), 110, 3, logo="星")
    for r in lots_in(100, AV[1] + 30, 127, 40, wx=(26, 26), wy=(22, 28)) + lots_in(160, AV[1] + 30, 240, 40, wx=(24, 30), wy=(22, 28)):
        h = U(90, 190)
        if visible(r, h):
            glass_tower(r, h, rng.choice([0, 2, 3]))
    # the forecourt: dark polished flags, a fountain, clipped trees, people in black
    px0, py0, px1, py1 = PLAZA
    for i in range(int((px1 - px0) / 2)):
        for j in range(int((py1 - py0) / 2)):
            if (i + j) % 2:
                SL.box((px0 + 1 + i * 2, py0 + 1 + j * 2, 0.0), (2, 2, 0.04), col=(0.035, 0.045, 0.07, 1), emit=OFF)
    fx_, fy_ = (px0 + px1) / 2, (py0 + py1) / 2 + 2
    PR.lathe((fx_, fy_, 0), [(5.0, 0), (5.0, 0.7), (4.5, 0.7)], n=20, col=(0.2, 0.22, 0.27, 1), emit=OFF)
    ST.lathe((fx_, fy_, 0.5), [(4.5, 0), (4.5, 0.08)], n=20, col=OFF, emit=sc((0.2, 0.75, 1.0), 3.5))
    PR.lathe((fx_, fy_, 0.5), [(1.2, 0), (0.8, 1.6), (1.8, 1.9), (1.8, 2.05)], n=12, col=(0.2, 0.22, 0.27, 1), emit=OFF)
    ST.lathe((fx_, fy_, 2.55), [(1.6, 0), (1.6, 0.06)], n=12, col=OFF, emit=sc((0.2, 0.75, 1.0), 5))
    ST.lathe((fx_, fy_, 2.6), [(0.16, 0), (0.05, 2.6)], n=6, col=OFF, emit=sc((0.6, 0.9, 1.0), 6))
    vents.append((fx_, fy_, 3.0))
    feet.append((fx_ - 5.2, fy_ - 5.2, fx_ + 5.2, fy_ + 5.2))
    for q in range(4):
        for bx_, by_ in ((px0 + 2.5, py0 + 4 + q * 6.5), (px1 - 2.5, py0 + 4 + q * 6.5)):
            PR.box((bx_, by_, 0), (2.2, 2.2, 0.7), col=(0.2, 0.22, 0.27, 1), emit=OFF)
            blob(PR, (bx_, by_, 2.0), 1.25, col=(0.05, 0.25, 0.2, 1), emit=OFF)
            ST.box((bx_, by_ - 1.15, 0.2), (1.8, 0.08, 0.12), col=OFF, emit=sc((0.3, 0.9, 1.0), 10))
            feet.append((bx_ - 1.3, by_ - 1.3, bx_ + 1.3, by_ + 1.3))
    crowd(px0 + 1, py0 + 1, px1 - 1, py1 - 1, 45, "suit")

    # the avenue: asphalt, a centre line, crossings, clipped trees, cabs at the kerb
    ax0 = EQ
    SL.box(((ax0 + 300) / 2, (AV[0] + AV[1]) / 2, 0.0), (300 - ax0, 13.0, 0.05), col=(0.03, 0.032, 0.04, 1), emit=OFF)
    SL.box(((-62 + WQ) / 2, (AV[0] + AV[1]) / 2, 0.0), (WQ + 62, 13.0, 0.05), col=(0.03, 0.032, 0.04, 1), emit=OFF)
    x = ax0 + 3
    while x < 260:
        SL.box((x, (AV[0] + AV[1]) / 2, 0.02), (2.6, 0.22, 0.05), col=(0.5, 0.5, 0.5, 1), emit=OFF)
        x += 5.5
    # crossings: three along the avenue, and one at the new town's end of its bridge. (Not at the old town's end: over
    # there the road has no paint on it at all, which is how it is known for the older.)
    for cx_ in (98.0, 128.0, 158.0, EQ + 3.2):
        t = AV[0] + 4.2
        while t < AV[1] - 4:
            SL.box((cx_, t, 0.02), (3.4, 0.55, 0.05), col=(0.5, 0.5, 0.5, 1), emit=OFF)
            t += 1.15
    x = ax0 + 6
    while x < 250:
        for yk, c_ in ((AV[1] - 1.6, (0.6, 0.9, 1.0)), (AV[0] + 1.6, (0.6, 0.9, 1.0))):
            PR.box((x, yk, 0), (0.16, 0.16, 6.5), col=METAL, emit=OFF)
            ST.box((x, yk + (-1.2 if yk > -90 else 1.2), 6.4), (0.4, 1.8, 0.1), col=OFF, emit=sc(c_, 70))
        if not in_rects(x + 7, AV[1] - 1.8, [SQUARE, PLAZA], 0.0):
            PR.box((x + 7, AV[1] - 1.8, 0), (1.8, 1.8, 0.6), col=(0.2, 0.22, 0.27, 1), emit=OFF)
            blob(PR, (x + 7, AV[1] - 1.8, 1.9), 1.1, col=(0.05, 0.25, 0.2, 1), emit=OFF)
        x += 14
    for x, yk, yaw_, col_ in ((90, AV[1] - 4.4, -1.5708, (0.6, 0.45, 0.03)), (112, AV[1] - 4.4, -1.5708, (0.6, 0.45, 0.03)), (120, AV[1] - 4.4, -1.5708, (0.03, 0.03, 0.04)),
                              (141, AV[0] + 4.4, 1.5708, (0.5, 0.5, 0.52)), (70, AV[0] + 4.4, 1.5708, (0.6, 0.45, 0.03)), (166, AV[1] - 4.4, -1.5708, (0.3, 0.04, 0.05))):
        car(x, yk, yaw_, col_)
    for x, yk, yaw_, col_ in ((104, AV[0] + 7.5, 1.5708, (0.05, 0.2, 0.5)), (150, AV[1] - 8.0, -1.5708, (0.6, 0.45, 0.03)), (52, AV[1] - 8.0, -1.5708, (0.5, 0.5, 0.52))):
        still(car, x, yk, yaw_, col_)      # on the road: the live scene has its own
    crowd(ax0, AV[1] - 3.2, 240, AV[1] - 0.4, 70, "suit")
    crowd(ax0, AV[0] + 0.4, 240, AV[0] + 3.2, 40, "suit")
    # the avenue's bridge over the Grand Canal: a flat deck hung from two masts. A mast carries the deck, so it does
    # not stand on it: it goes on down beside the deck's edge into the water, as a pier on a footing at the waterline.
    # (Both stand in the middle of the canal, and the lantern boats pass a clear metre to either side: main.js.)
    PR.box((XG, (AV[0] + AV[1]) / 2, -0.7), (CW + 2 * QW + 2, 15, 0.7), col=(0.2, 0.21, 0.25, 1), emit=OFF)
    SL.box((XG, (AV[0] + AV[1]) / 2, 0.0), (CW + 2 * QW + 2, 13, 0.05), col=(0.03, 0.032, 0.04, 1), emit=OFF)
    x = ax0 + 3 - 5.5      # the centre line comes over the bridge with the avenue, and stops where the old town starts
    while x - 1.3 > WQ:
        SL.box((x, (AV[0] + AV[1]) / 2, 0.02), (2.6, 0.22, 0.05), col=(0.5, 0.5, 0.5, 1), emit=OFF)
        x -= 5.5
    for yk in (AV[0] + 2.2, AV[1] - 2.2):
        PR.box((XG, yk, 0), (CW + 2 * QW, 0.25, 1.0), col=(0.6, 0.62, 0.66, 1), emit=OFF)
        ST.box((XG, yk - 0.2, 0.85), (CW + 2 * QW, 0.1, 0.12), col=OFF, emit=sc(NEON["cyan"], 20))
        top = Vector((XG, yk, 24))
        PR.box((XG, yk, 0), (1.4, 1.4, 24), taper=(0.5, 0.5), col=(0.6, 0.62, 0.66, 1), emit=OFF)
        PR.box((XG, yk, WATER_Z - 1.0), (1.6, 1.6, 1.0 - WATER_Z), col=(0.6, 0.62, 0.66, 1), emit=OFF)
        PR.box((XG, yk, WATER_Z - 0.4), (2.4, 2.4, 1.0), col=(0.2, 0.21, 0.25, 1), emit=OFF)
        beacons.append((XG, yk, 24.4))
        for q in range(1, 6):      # stays in a fan: the one made fast highest on the mast lands farthest along the deck, so none crosses another
            for s_ in (-1, 1):
                beam(ST, top - Z * ((6 - q) * 1.2), Vector((XG + s_ * q * 3.3, yk, 1.0)), 0.09, col=OFF, emit=sc((0.6, 0.9, 1.0), 6))
    dice = rng.getstate()      # for the still wallpapers, a few on their way over it (the live scene has its own: cross); the dice put back after
    for x_, y_ in ((XG - 13, AV[1] - 3.6), (XG + 6, AV[1] - 3.5), (XG - 4, AV[0] + 3.6), (XG + 15, AV[0] + 3.7)):
        person(x_, y_, 0.06, live=False)
    rng.setstate(dice)

    # =========================================================================================
    # THE DOCKS, under the avenue: boxes in rows, a crane over the water, tanks, sheds
    # =========================================================================================
    SL.box(((EQ + 300) / 2, (AV[0] - 300) / 2, 0.0), (300 - EQ, 300 + AV[0], 0.04), col=(0.085, 0.085, 0.09, 1), emit=OFF)
    crane_x, crane_y = EQ + 9.0, -134.0
    SHEDS = (((66.0, -158.0, 98.0, -136.0), "機械"), ((104.0, -176.0, 134.0, -154.0), "鉄"))
    TANKS = [(112.0 + q * 13, -126.0 - q * 2) for q in range(3)]
    yard_skip = [(crane_x - 9, crane_y - 13, crane_x + 9, crane_y + 13)] + [(r[0] - 7, r[1] - 7, r[2], r[3]) for r, _ in SHEDS] \
        + [(tx - 6, ty - 6, tx + 6, ty + 6) for tx, ty in TANKS]
    yard = []
    y = AV[0] - 3.4
    row_i = 0
    while y > -200:
        x = EQ + 20 + (row_i % 2) * 3
        while x < 250:
            r = (x - 3.05, y - 1.22, x + 3.05, y + 1.22)
            if not hits(r, yard_skip, 1) and rng.random() < 0.84:
                nmax = int(min(sight_cap(r, lo=3.0, k=0.62), 13.2) / 2.6)
                n = rng.randint(max(1, nmax - 2), max(1, nmax))
                if visible(r, n * 2.6):
                    for q in range(n):
                        bc_ = rng.choice(BOXES)
                        bx_ = x + U(-0.12, 0.12)
                        PR.box((bx_, y, q * 2.6), (6.06, 2.44, 2.56), col=(*bc_, 0.25), emit=OFF)      # 0.25: corrugated
                        PR.box((x - 3.04, y, q * 2.6 + 0.2), (0.06, 2.1, 2.2), col=c4(bc_, 0.55), emit=OFF)
                        livery((bx_, y - 1.22, q * 2.6), NY, bc_)
                    feet.append(r)
                    yard.append((x, y, n))
            x += 6.5 if rng.random() < 0.75 else 10.5
        y -= 3.3 if row_i % 2 == 0 else 7.5      # pairs of rows, an aisle between pairs
        row_i += 1
    # A yard crane over one pair of rows: it is what stacks them. It straddles the pair and runs on rails of its own
    # laid along the rows, in the aisles either side; a trolley on its girders carries a box over the stack it is for.
    gy = AV[0] - 3.4 - 3.3 - 7.5 - 1.65
    under = min([s for s in yard if abs(s[1] - (gy + 1.65)) < 0.1] or [(79.0, gy + 1.65, 2)], key=lambda s: abs(s[0] - 79.0))
    gx, ty_, zb = under[0], under[1], under[2] * 2.6 + 1.1
    og, gsteel = (0.58, 0.2, 0.03, 1), (0.42, 0.44, 0.48, 1)
    for ay in (-4.3, 4.3):
        PR.box((78.0, gy + ay, 0), (52, 1.2, 0.1), col=(0.12, 0.12, 0.13, 1), emit=OFF)       # the track's bed
        PR.box((78.0, gy + ay, 0.1), (52, 0.22, 0.16), col=METAL, emit=OFF)                   # and its rail
        for xe in (52.2, 103.8):
            PR.box((xe, gy + ay, 0.1), (0.5, 0.8, 0.8), col=(0.5, 0.06, 0.05, 1), emit=OFF)
        beam(PR, (gx - 5.0, gy + ay, 1.7), (gx + 5.0, gy + ay, 1.7), 0.7, col=og, emit=OFF)   # the sill over each truck of wheels
        for wx in (-4.4, -3.2, 3.2, 4.4):
            PR.box((gx + wx, gy + ay, 0.26), (0.95, 0.42, 0.95), col=gsteel, emit=OFF)
        for ax in (-4.2, 4.2):
            PR.box((gx + ax, gy + ay, 1.7), (0.7, 0.7, 18.0), col=og, emit=OFF)
            ST.box((gx + ax * 1.14, gy + ay, 2.1), (0.25, 0.25, 0.22), col=OFF, emit=sc((1, 0.55, 0.15), 30))
        beam(PR, (gx - 4.2, gy + ay, 19.4), (gx + 4.2, gy + ay, 19.4), 0.8, col=og, emit=OFF)
        beam(PR, (gx - 4.2, gy + ay, 2.2), (gx + 4.2, gy + ay, 12.0), 0.3, col=og, emit=OFF)
    for ax in (-4.2, -1.4, 1.4, 4.2):
        beam(PR, (gx + ax, gy - 4.9, 19.4), (gx + ax, gy + 4.9, 19.4), 0.9 if abs(ax) < 2 else 0.6, col=og, emit=OFF)
    for ax, ay in ((-1.4, -3.0), (1.4, 3.0)):      # floodlights under the girders
        ST.box((gx + ax, gy + ay, 18.75), (0.7, 0.7, 0.2), col=OFF, emit=sc((1, 0.62, 0.25), 90))
    PR.box((gx, ty_, 19.85), (3.6, 2.2, 0.9), col=DARK, emit=OFF)                             # the trolley, its cab slung beside it
    PR.box((gx + 2.9, ty_, 17.4), (1.6, 1.6, 1.9), col=(0.6, 0.6, 0.62, 1), emit=OFF)
    ST.obox((gx + 2.9, ty_ - 0.82, 18.5), NY, 1.1, 0.8, 0.04, col=OFF, emit=sc((1, 0.8, 0.5), 6))
    hang(gx, ty_, 19.85, zb, (0, 1), og, BOXES[2])
    blocks.extend((gx - 5.2, gy + ay - 0.45, gx + 5.2, gy + ay + 0.45) for ay in (-4.3, 4.3))      # its sills are at head height
    beacons.append((gx, gy, 20.3))
    y = AV[0] - 10.0
    while y > -190:      # yellow lines down the aisles, and masts of sodium light
        SL.box(((EQ + 260) / 2, y, 0.02), (260 - EQ, 0.2, 0.04), col=(0.5, 0.4, 0.03, 1), emit=OFF)
        y -= 10.8
    for mx__, my__ in ((EQ + 14, -112), (88, -108), (132, -110), (70, -136), (112, -140), (150, -132), (96, -160)):
        if free(mx__, my__, 1.0):
            blocks.append((mx__ - 0.15, my__ - 0.15, mx__ + 0.15, my__ + 0.15))
            PR.box((mx__, my__, 0), (0.3, 0.3, 17), col=METAL, emit=OFF)
            PR.box((mx__, my__, 17), (2.4, 2.4, 0.3), col=METAL, emit=OFF)
            for k in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                ST.box((mx__ + k[0] * 0.9, my__ + k[1] * 0.9, 16.75), (0.8, 0.8, 0.2), col=OFF, emit=sc((1, 0.55, 0.15), 130))
            beacons.append((mx__, my__, 17.6))
    # the crane: four legs, a boom out over the canal, a box on the hook. It travels the quay on two rails, a truck
    # of four steel wheels under each leg, and a sill beam tying each pair of legs together above them.
    lg = (0.55, 0.38, 0.03, 1)
    steel = (0.42, 0.44, 0.48, 1)
    for ax in (-6, 6):
        PR.box((crane_x + ax, crane_y - 3, 0), (1.3, 62, 0.1), col=(0.12, 0.12, 0.13, 1), emit=OFF)       # the track's bed
        PR.box((crane_x + ax, crane_y - 3, 0.1), (0.24, 62, 0.16), col=METAL, emit=OFF)                   # and its rail
        for ye in (-34, 28):                                                                              # stops at the ends
            PR.box((crane_x + ax, crane_y + ye, 0.1), (0.9, 0.5, 0.9), col=(0.5, 0.06, 0.05, 1), emit=OFF)
        beam(PR, (crane_x + ax, crane_y - 9, 2.5), (crane_x + ax, crane_y + 9, 2.5), 0.9, col=lg, emit=OFF)
    for ax, ay in ((-6, -9), (6, -9), (6, 9), (-6, 9)):
        PR.box((crane_x + ax, crane_y + ay, 1.8), (1.2, 1.2, 24.2), col=lg, emit=OFF)
        PR.box((crane_x + ax, crane_y + ay, 1.2), (1.0, 5.6, 0.6), col=c4(lg, 0.8), emit=OFF)             # the truck
        ST.box((crane_x + ax, crane_y + ay + (2.5 if ay > 0 else -2.5), 1.8), (0.3, 0.3, 0.25), col=OFF, emit=sc((1, 0.55, 0.15), 30))   # its warning lamp
        for wy in (-2.0, -0.7, 0.7, 2.0):
            PR.box((crane_x + ax, crane_y + ay + wy, 0.26), (0.5, 1.1, 1.1), col=steel, emit=OFF)
            for side in (-1, 1):
                PR.box((crane_x + ax + side * 0.27, crane_y + ay + wy, 0.56), (0.06, 0.5, 0.5), col=DARK, emit=OFF)
    for ay in (-9, 9):
        beam(PR, (crane_x - 6, crane_y + ay, 25.4), (crane_x + 6, crane_y + ay, 25.4), 1.2, col=lg, emit=OFF)
        beam(PR, (crane_x - 6, crane_y + ay, 2), (crane_x + 6, crane_y + ay, 24), 0.4, col=lg, emit=OFF)
    for ax in (-6, 6):
        beam(PR, (crane_x + ax, crane_y - 9, 14), (crane_x + ax, crane_y + 9, 14), 0.8, col=lg, emit=OFF)
    for ay in (-3.2, 3.2):
        beam(PR, (crane_x - 34, crane_y + ay, 27.5), (crane_x + 14, crane_y + ay, 27.5), 1.3, col=lg, emit=OFF)
    for q in range(9):
        beam(PR, (crane_x - 34 + q * 6, crane_y - 3.2, 27.5), (crane_x - 34 + q * 6, crane_y + 3.2, 27.5), 0.5, col=lg, emit=OFF)
    beam(PR, (crane_x, crane_y, 27.5), (crane_x, crane_y, 37), 1.0, col=lg, emit=OFF)
    for ay in (-3.2, 3.2):
        beam(PR, (crane_x, crane_y + ay * 0.2, 36.8), (crane_x - 33, crane_y + ay, 28), 0.22, col=DARK, emit=OFF)
        beam(PR, (crane_x, crane_y + ay * 0.2, 36.8), (crane_x + 13.5, crane_y + ay, 28), 0.22, col=DARK, emit=OFF)
    beacons.extend([(crane_x, crane_y, 37.5), (crane_x - 34, crane_y, 28.6), (crane_x + 14, crane_y, 28.6)])
    trolley_x = XG + 3
    PR.box((trolley_x, crane_y, 25.6), (3.4, 5.4, 1.6), col=DARK, emit=OFF)
    PR.box((trolley_x + 2.6, crane_y + 2.2, 23.2), (2.4, 2.4, 2.4), col=(0.6, 0.6, 0.62, 1), emit=OFF)     # the driver's cab
    ST.obox((trolley_x + 1.38, crane_y + 2.2, 24.3), NX, 1.6, 1.0, 0.04, col=OFF, emit=sc((1, 0.8, 0.5), 6))
    hang(trolley_x, crane_y, 25.6, 9.8, (1, 0), lg, BOXES[1])
    # Nobody stands or walks on the line of either rail between the legs: a truck of wheels under each leg, and the sill
    # beam over the whole of it barely clear of a head. (Somebody under it is drawn in front of it: the live people are
    # let through whatever is within a step of them, for the ground's sake.)
    blocks.extend((crane_x + ax - 0.6, crane_y - 11.9, crane_x + ax + 0.6, crane_y + 11.9) for ax in (-6, 6))
    ST.box((trolley_x, crane_y, 27.0), (0.5, 0.5, 0.3), col=OFF, emit=sc((1, 0.55, 0.15), 40))
    # the barge under it, half loaded
    bgx = XG + 4.5
    PR.box((bgx, crane_y - 2, WATER_Z - 0.4), (7.5, 30, 2.0), taper=(1.06, 1.03), col=(0.12, 0.13, 0.16, 1), emit=OFF)
    barge_at = [bgx - 3.75 * 1.06, crane_y - 2 - 15 * 1.03, bgx + 3.75 * 1.06, crane_y - 2 + 15 * 1.03]      # the water it takes up: the lantern boats go round (main.js)
    PR.box((bgx, crane_y - 14.5, WATER_Z + 1.6), (5.5, 4.0, 3.2), col=(0.6, 0.6, 0.62, 1), emit=OFF)
    ST.obox((bgx - 2.77, crane_y - 14.5, WATER_Z + 3.7), NX, 2.6, 1.0, 0.04, col=OFF, emit=sc((1, 0.8, 0.5), 6))
    for q, (ox, oy, nn) in enumerate(((-1.4, -8, 2), (1.4, -8, 1), (-1.4, 6, 2), (1.4, 6, 2), (-1.4, 12.6, 1))):
        for k in range(nn):
            PR.box((bgx + ox, crane_y - 2 + oy, WATER_Z + 1.6 + k * 2.6), (2.44, 6.06, 2.56), col=(*BOXES[(q + k) % 7], 0.25), emit=OFF)
            livery((bgx + ox - 1.22, crane_y - 2 + oy, WATER_Z + 1.6 + k * 2.6), NX, BOXES[(q + k) % 7])
    # a shed with a saw-tooth roof, tanks, a pipe run
    def forklift(o, yaw):
        """A fork-lift truck, forks along its own +y, a crate on them and a driver at the wheel."""
        paint, crate = (0.62, 0.45, 0.03, 1), (0.36, 0.24, 0.11, 0.7)      # 0.7: boards (look.py)
        lift = 0.9
        lbox(PR, o, yaw, (0, -0.15, 0.28), (1.15, 1.9, 0.7), col=paint, emit=OFF)
        lbox(PR, o, yaw, (0, -0.95, 0.28), (1.19, 0.55, 1.05), col=(0.1, 0.1, 0.11, 1), emit=OFF)        # the weight at its back
        lbox(PR, o, yaw, (0, -0.35, 0.98), (0.6, 0.55, 0.22), col=DARK, emit=OFF)                        # the seat
        for sx in (-0.52, 0.52):
            for sy in (0.4, -0.75):
                lbox(PR, o, yaw, (sx, sy, 0.98), (0.08, 0.08, 1.5), col=DARK, emit=OFF)                  # the cage over the driver
            lbox(PR, o, yaw, (sx * 0.73, 0.88, 0.12), (0.14, 0.16, 3.1), col=paint, emit=OFF)            # the mast
            lbox(PR, o, yaw, (sx * 0.58, 1.6, lift), (0.14, 1.25, 0.07), col=METAL, emit=OFF)            # the forks
            lbox(PR, o, yaw, (sx * 1.08, 0.5, 0), (0.24, 0.62, 0.62), col=DARK, emit=OFF)                # wheels
            lbox(PR, o, yaw, (sx, -0.85, 0), (0.2, 0.5, 0.5), col=DARK, emit=OFF)
            lbox(ST, o, yaw, (sx * 0.8, 0.82, 1.0), (0.16, 0.06, 0.12), col=OFF, emit=sc((1, 0.85, 0.6), 10))   # its lamps
        lbox(PR, o, yaw, (0, -0.18, 2.48), (1.15, 1.3, 0.08), col=DARK, emit=OFF)
        lbox(PR, o, yaw, (0, 0.88, 3.1), (0.88, 0.14, 0.12), col=DARK, emit=OFF)
        lbox(PR, o, yaw, (0, 1.0, lift), (1.0, 0.1, 0.6), col=DARK, emit=OFF)
        lbox(PR, o, yaw, (0, 1.65, lift + 0.07), (1.2, 1.1, 0.14), col=WOOD, emit=OFF)                   # a pallet, and the crate on it
        lbox(PR, o, yaw, (0, 1.65, lift + 0.21), (1.1, 1.0, 1.0), col=crate, emit=OFF)
        lbox(ST, o, yaw, (0, -0.6, 2.56), (0.16, 0.16, 0.14), col=OFF, emit=sc((1, 0.5, 0.1), 18))       # the lamp that turns when it moves
        lbox(PR, o, yaw, (0, -0.33, 1.2), (0.5, 0.4, 0.62), col=(0.05, 0.12, 0.3, 1), emit=OFF)          # and whoever drives it, in a hard hat
        lbox(PR, o, yaw, (0, -0.33, 1.82), (0.4, 0.4, 0.36), col=c4(SKIN[1]), emit=OFF)
        lbox(PR, o, yaw, (0, -0.33, 2.16), (0.46, 0.46, 0.12), col=(0.7, 0.7, 0.68, 1), emit=OFF)

    def workshop(dx, y0, x0, x1, top):
        """What is seen through the machine shed's open door (its middle at dx, in the wall at y0; the bay behind it
        from x0 to x1, `top` high). The eye looks in from the left and from above, so what is to be seen stands
        near the door and over to the right: a fork-lift bringing a crate out, crates, the machine the shed is named
        for on its skid, drums of oil, a rack along the wall. Lamps under the roof, which the door's head hides."""
        crate = (0.36, 0.24, 0.11, 0.7)
        PR.box(((x0 + x1) / 2, y0 + 4.5, 0.03), (x1 - x0, 9.0, 0.05), col=(0.3, 0.3, 0.31, 1), emit=OFF)       # a swept floor
        PR.box((x1 - 0.03, y0 + 4.5, 0.08), (0.06, 9.0, top - 0.08), col=(0.5, 0.5, 0.47, 1), emit=OFF)        # and walls that were whitewashed once
        PR.box(((x0 + x1) / 2, y0 + 8.97, 0.08), (x1 - x0, 0.06, top - 0.08), col=(0.5, 0.5, 0.47, 1), emit=OFF)
        for i in range(14):                                                                                    # the line not to stand on
            PR.box((dx - 3.25 + i * 0.5, y0 + 0.3, 0.08), (0.5, 0.3, 0.02), col=(0.5, 0.4, 0.03, 1) if i % 2 else (0.02, 0.02, 0.02, 1), emit=OFF)
        for lx, ly in ((dx + 0.3, y0 + 2.4), (dx + 3.6, y0 + 4.6)):
            ST.box((lx, ly, top - 0.14), (2.6, 0.35, 0.12), col=OFF, emit=sc((1, 0.85, 0.6), 110))
        forklift((dx - 1.0, y0 + 1.8, 0.08), math.pi + 0.45)      # turned a little, so that its side is seen and not only the crate
        for ox, oy, oz, s_ in ((2.6, 1.0, 0.08, 1.2), (2.65, 1.05, 1.28, 1.0), (4.0, 1.2, 0.08, 1.0)):         # crates waiting to go
            PR.box((dx + ox, y0 + oy, oz), (s_, s_, s_), 0.1 * oz, col=crate, emit=OFF)
        mx_, my_ = dx + 3.9, y0 + 3.5                                                                          # the machine: a diesel set on a skid
        PR.box((mx_, my_, 0.08), (2.7, 1.5, 0.25), col=DARK, emit=OFF)
        PR.box((mx_ - 0.35, my_, 0.33), (1.7, 1.25, 1.35), col=(0.06, 0.3, 0.27, 1), emit=OFF)
        PR.box((mx_ + 0.95, my_, 0.33), (0.75, 1.1, 1.0), col=(0.6, 0.22, 0.04, 1), emit=OFF)
        PR.lathe((mx_ + 0.95, my_, 1.33), [(0.32, 0), (0.32, 0.5), (0.1, 0.62), (0.0, 0.64)], n=8, col=METAL, emit=OFF)
        PR.box((mx_ - 0.9, my_ + 0.3, 1.68), (0.16, 0.16, 1.1), col=METAL, emit=OFF)                           # its exhaust
        PR.obox((mx_ - 0.5, my_ - 0.63, 1.2), NY, 0.8, 0.5, 0.04, col=DARK, emit=OFF)                          # and a panel of little lamps
        for i, lc in enumerate(((0.1, 1, 0.3), (1, 0.6, 0.1), (1, 0.08, 0.05))):
            ST.obox((mx_ - 0.74 + i * 0.24, my_ - 0.68, 1.26), NY, 0.1, 0.1, 0.03, col=OFF, emit=sc(lc, 14))
        for ox, oy, dc in ((0.9, 4.0, (0.05, 0.2, 0.5)), (1.65, 4.15, (0.05, 0.2, 0.5)), (1.25, 4.75, (0.5, 0.06, 0.05))):   # drums
            PR.lathe((dx + ox, y0 + oy, 0.08), [(0.3, 0), (0.3, 0.9), (0.0, 0.93)], n=10, col=c4(dc), emit=OFF)
        rx = x1 - 0.4                                                                                          # a rack down the right-hand wall
        for ry in (y0 + 2.4, y0 + 5.4):
            PR.box((rx, ry, 0.08), (0.7, 0.08, 2.9), col=METAL, emit=OFF)
        for k in range(3):
            PR.box((rx, y0 + 3.9, 0.5 + k * 0.95), (0.7, 3.0, 0.06), col=METAL, emit=OFF)
            for j in range(4):
                if (j + k) % 3:
                    PR.box((rx, y0 + 2.85 + j * 0.7, 0.56 + k * 0.95), (0.55, 0.5, 0.36 + 0.1 * ((j + k) % 2)),
                           col=c4(((0.4, 0.3, 0.18), (0.08, 0.3, 0.3), (0.45, 0.12, 0.08))[(j * 2 + k) % 3]), emit=OFF)

    door = lambda r, q: r[0] + 5.5 + q * 10.5
    for r, wd in SHEDS:
        h = min(sight_cap(r), 11.0)
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        body, opened = (0.2, 0.25, 0.28, 1), wd == "機械"
        if opened:      # the machine shed stands open at its first door. A box cannot: it is built round a bay instead
            bx0, bx1, by1, bh = door(r, 0) - 3.5, door(r, 0) + 6.5, r[1] + 9.0, 6.3
            for x0_, y0_, z0_, x1_, y1_, z1_ in ((r[0], r[1], 0, bx0, r[3], h), (bx1, r[1], 0, r[2], r[3], h), (bx0, by1, 0, bx1, r[3], h),
                                                 (bx0, r[1], bh, bx1, by1, h), (door(r, 0) + 3.5, r[1], 0, bx1, r[1] + 0.3, bh)):
                PR.box(((x0_ + x1_) / 2, (y0_ + y1_) / 2, z0_), (x1_ - x0_, y1_ - y0_, z1_ - z0_), col=body, emit=OFF)
            workshop(door(r, 0), r[1], bx0, bx1, bh)
        else:
            PR.box((cx, cy, 0), (r[2] - r[0], r[3] - r[1], h), col=body, emit=OFF)
        for q in range(4):
            PR.box((r[0] + 4 + q * 8, cy, h), (8, r[3] - r[1], 2.2), taper=(0.08, 1), col=(0.13, 0.16, 0.18, 1), emit=OFF)
        for q in range(3):
            if opened and q == 0:      # its shutter rolled up under the lintel
                PR.obox((door(r, q), r[1] - 0.05, 5.72), NY, 7.2, 0.56, 0.4, col=(0.3, 0.12, 0.05, 1), emit=OFF)
                for k in (-1, 1):
                    PR.obox((door(r, q) + k * 3.55, r[1] - 0.05, 3.0), NY, 0.14, 6.0, 0.14, col=METAL, emit=OFF)
            else:
                PR.obox((door(r, q), r[1] - 0.05, 3.0), NY, 7, 6, 0.1, col=(0.3, 0.12, 0.05, 1), emit=OFF)
            ST.obox((door(r, q), r[1] - 0.3, 6.6), NY, 1.6, 0.3, 0.2, col=OFF, emit=sc((1, 0.55, 0.15), 22))
        sign(SG, Vector((r[0] - 0.3, cy, h - 3)), NX, 9, 4, ["orange", "yellow", "white"], vert=False, word=wd, th=0.3)
        feet.append(r)
    for tx, ty in TANKS:
        hh = min(sight_cap((tx - 5, ty - 5, tx + 5, ty + 5)), 10.0)
        PR.lathe((tx, ty, 0), [(5.0, 0), (5.0, hh), (4.2, hh + 0.9), (0.5, hh + 1.2)], n=16, col=(0.62, 0.62, 0.6, 1), emit=OFF)
        PR.lathe((tx, ty, hh * 0.55), [(5.06, 0), (5.06, 1.2)], n=16, col=RED, emit=OFF)
        beam(PR, (tx - 5.2, ty - 1.5, 0), (tx - 5.2, ty - 1.5, hh + 1), 0.25, col=METAL, emit=OFF)
        feet.append((tx - 5.3, ty - 5.3, tx + 5.3, ty + 5.3))
    for q in range(3):
        beam(PR, (EQ + 2, AV[0] - 6 - q * 0.7, 2.6 + q * 0.5), (EQ + 2, -116, 2.6 + q * 0.5), 0.45, col=c4(((0.5, 0.1, 0.05), (0.2, 0.21, 0.24), (0.05, 0.25, 0.3))[q]), emit=OFF)
    for yy in range(-116, int(AV[0]) - 5, 5):
        PR.box((EQ + 2, yy, 0), (0.25, 2.0, 2.6), col=METAL, emit=OFF)
        blocks.append((EQ + 2 - 0.13, yy - 1.0, EQ + 2 + 0.13, yy + 1.0))
    for yy in range(-170, int(AV[0]) - 2, 2):      # hazard stripes along the dock edge
        SL.box((EQ - QW + 1.0, yy + 0.5, 0.02), (1.2, 1.0, 0.04), col=(0.5, 0.4, 0.03, 1) if (yy // 2) % 2 else (0.02, 0.02, 0.02, 1), emit=OFF)
    crowd(EQ - QW + 2, -170, 160, AV[0] - 2, 60, "worker")

    # =========================================================================================
    # bridges, megatower of the old harbour corner, ground and water
    # =========================================================================================
    arch_bridge(*SPANS["shrine"], crossing=2)                                                     # shrine to the tenements, in red
    arch_bridge(*SPANS["lane"], deck_col=(0.3, 0.29, 0.27, 1), rail_col=(0.3, 0.29, 0.27, 1), crossing=2, stone=True)   # the market's stone bridge
    arch_bridge(*SPANS["grand"], deck_col=WOOD, rail_col=RED, folk=6, crossing=3)                # old town to the pleasure quarter

    # The boat landing in the corner at the head of the Grand Canal, which was a sharp one: a stone apron across it,
    # steps down from that, and a foot just above the water where a boat can come alongside. A stone lantern at each
    # end of the stair head and a mooring post off each end of the foot; the quays' tall lamps stop well short of it,
    # and leave the way onto it open. A few people have come down to the water (the dice are put back after them).
    hx, hy = XG + HC, YL + HC
    apron, foot, edge = LANDING
    foot_z, treads = WATER_Z + 0.35, 4

    def wedge(d0, d1, top):
        """The corner filled between the lines that meet its two walls d0 and d1 metres along them, up to `top`: in
        flagstones, as the stone bridge's deck (look.py, M_attr)."""
        q = [(hx - d0, hy), (hx - d1, hy), (hx, hy - d1), (hx, hy - d0)]
        PR.add([(x, y, z) for z in (-3.2, top) for x, y in q], BOXF, col=(0.3, 0.29, 0.27, 0.9), emit=OFF)

    along = lambda d, f: (hx - d * (1 - f), hy - d * f)      # the point f of the way along such a line
    wedge(0, apron, 0.03)
    for k in range(treads):
        wedge(apron + k * (foot - apron) / treads, apron + (k + 1) * (foot - apron) / treads, foot_z * (k + 1) / (treads + 1))
    wedge(foot, edge, foot_z)
    for f in (0.1, 0.9):
        toro(*along(apron - 1.0, f))
        PR.box((*along(edge + 0.5, 0.5 + (f - 0.5) * 0.85), -3.0), (0.3, 0.3, 2.3), col=RED, emit=OFF)
    dice = rng.getstate()
    for f, d in ((0.3, foot + 1.4), (0.42, foot + 2.0), (0.7, foot + 1.1)):
        person(*along(d, f), foot_z + 0.06)
    rng.setstate(dice)

    GX0, GX1, GY0, GY1 = -330, 330, -330, 330
    gv, gf = [], []
    yy = GY0
    while yy < GY1:
        run0 = None
        xx = GX0
        while xx <= GX1:
            land = xx < GX1 and not in_rects(xx + 1, yy + 1, WATER)
            if land and run0 is None:
                run0 = xx
            if not land and run0 is not None:
                b0 = len(gv)
                gv += [(run0, yy, 0), (xx, yy, 0), (xx, yy + 2, 0), (run0, yy + 2, 0)]
                gf.append((b0, b0 + 1, b0 + 2, b0 + 3))
                run0 = None
            xx += 2
        yy += 2
    gm = bpy.data.meshes.new("Ground")
    gm.from_pydata(gv, [], gf)
    gm.materials.append(M["ground"])
    coll.objects.link(bpy.data.objects.new("Ground", gm))
    wm_ = bpy.data.meshes.new("Water")
    wm_.from_pydata([(GX0, GY0, WATER_Z), (GX1, GY0, WATER_Z), (GX1, GY1, WATER_Z), (GX0, GY1, WATER_Z)], [], [(0, 1, 2, 3)])
    wm_.materials.append(M["water"])
    coll.objects.link(bpy.data.objects.new("Water", wm_))
    for wr in WATER:      # quay walls with a kerb, and mooring posts: but no kerb across the landing's apron, and no posts in its steps
        for xx in range(int(max(wr[0], -200)), int(wr[2]), 2):
            for yy in range(int(max(wr[1], -200)), int(wr[3]), 2):
                out = hx - xx - 1 + hy - yy - 1      # how far out from the corner at the head of the Grand Canal, as the landing counts it
                for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                    if not in_rects(xx + 1 + dx, yy + 1 + dy, WATER):
                        PR.box((xx + 1 + dx * 0.575, yy + 1 + dy * 0.575, -3.2), (2 if dx == 0 else 0.3, 2 if dy == 0 else 0.3, 3.19 if out < apron + 0.5 else 3.45),
                               col=STONE, emit=OFF)
                        if (xx + yy) % 12 == 0 and out > edge + 1:
                            PR.box((xx + 1 + dx * 0.36, yy + 1 + dy * 0.36, -3.0), (0.3, 0.3, 2.3), col=RED, emit=OFF)

    BC = MB("Beacons", ("col", "emit"))
    for p in beacons:
        BC.lathe((p[0], p[1], p[2] - 0.25), [(0.0, 0), (0.25, 0.25), (0.0, 0.5)], n=6, col=(0.2, 0.01, 0.01, 1), emit=OFF)

    B.build(coll, M["building"])
    PR.build(coll, M["attr"])
    STILL.build(coll, M["attr"])
    HUNG.build(coll, M["attr"])
    LOADS.build(coll, M["attr"])
    SCREENS.build(coll, M["attr"])
    SL.build(coll, M["slab"])
    wm_p.build(coll, M["water"])
    BC.build(coll, M["attr"])
    for g_, mb in SG.items():
        ob = mb.build(coll, M["attr"], "" if g_ == "static" else g_.replace("halo_", ""))
        if g_.startswith("halo_"):      # light only: not seen, not mirrored, casting no shadow
            ob.visible_camera = ob.visible_glossy = ob.visible_transmission = ob.visible_shadow = False

    # --- camera, moonlight, sky ----------------------------------------------------------------
    cd = bpy.data.cameras.new("PanoCam")
    cd.type, cd.ortho_scale, cd.sensor_fit = "ORTHO", WM, "HORIZONTAL"
    cd.clip_start, cd.clip_end = 10.0, 4000.0
    cam = bpy.data.objects.new("PanoCam", cd)
    coll.objects.link(cam)
    CAM_D = 1500.0
    rm = Matrix((RIGHT, UP, -VDIR)).transposed().to_4x4()
    rm.translation = -VDIR * CAM_D
    cam.matrix_world = rm
    scene.camera = cam

    ld = bpy.data.lights.new("Moon", "SUN")
    ld.energy, ld.color, ld.angle = MOON, (0.55, 0.66, 1.0), math.radians(6)
    moon = bpy.data.objects.new("Moon", ld)
    coll.objects.link(moon)
    moon.rotation_euler = Vector((0.62, 0.22, -0.75)).normalized().to_track_quat("-Z", "Y").to_euler()

    world = bpy.data.worlds.get("CyberSky") or bpy.data.worlds.new("CyberSky")
    try:
        world.use_nodes = True
    except Exception:
        pass
    world.node_tree.nodes.clear()
    g = G(world.node_tree)
    tc = g.n("ShaderNodeTexCoord")
    sz = g.n("ShaderNodeSeparateXYZ"); g.link(tc.outputs["Generated"], sz.inputs[0])
    ramp = g.n("ShaderNodeValToRGB")
    g.link(sz.outputs[2], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.5, 0.12, 0.42, 1)
    e[1].position, e[1].color = 0.75, (0.05, 0.09, 0.32, 1)
    bg = g.n("ShaderNodeBackground")
    g.link(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = SKY
    g.link(bg.outputs[0], g.n("ShaderNodeOutputWorld").inputs["Surface"])
    scene.world = world

    vl = bpy.context.view_layer
    for lg_ in GROUPS:
        if lg_ not in vl.lightgroups:
            vl.lightgroups.add(name=lg_)
    if "wet" not in vl.aovs:
        a = vl.aovs.add()
        a.name, a.type = "wet", "VALUE"
    if "lamp" not in vl.aovs:
        a = vl.aovs.add()
        a.name, a.type = "lamp", "COLOR"
    vl.use_pass_z = True

    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"
    prefs.get_devices()
    for dv in prefs.devices:
        dv.use = dv.type == "METAL"
    cy = scene.cycles
    cy.device = "GPU"
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.use_preview_denoising = True
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.volume_bounces = 5, 2, 3, 2, 0
    cy.sample_clamp_indirect, cy.sample_clamp_direct = 6.0, 0.0
    cy.blur_glossy = 0.5
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.use_light_tree = True
    cy.samples, cy.preview_samples = 64, 48
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = PANO_W, PANO_H, 25
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = -3.0

    # --- what the live layer draws over the bake ------------------------------------------------
    lanes = []

    def lane(a, b, n, speed):
        lanes.append(dict(a=list(a), b=list(b), n=n, speed=speed))

    for y_, k in ((AV[1] - 8.0, 1), (AV[0] + 7.5, -1)):      # cabs on the avenue: over its bridge and into the old town
        a, b = (-58.0, y_, 0.05), (255.0, y_, 0.05)
        lane(a if k > 0 else b, b if k > 0 else a, 7, U(8.5, 10))

    # Some of those standing about stroll off a little way and come back: straight, over ground that is clear, inside
    # the place they were put. Chosen with dice of their own, so that the town is built the same as before.
    amble = random.Random(5)
    for who, roam in zip(idle, roams):
        if roam is None or amble.random() > 0.3:
            continue
        for _ in range(6):
            a, far = amble.uniform(0, 6.2832), amble.uniform(4.0, 12.0)
            dx, dy = math.cos(a) * far, math.sin(a) * far
            way = [(who[0] + dx * q / 24, who[1] + dy * q / 24) for q in range(25)]
            if all(roam[0] <= x <= roam[2] and roam[1] <= y <= roam[3] and free(x, y, 0.8) and not in_rects(x, y, [ROAD], 0.5) and not in_rects(x, y, blocks, 0.8)
                   for x, y in way):
                if not any(in_rects(x, y, booths, 1.1) for x, y in way):      # not where it would take an umbrella under a stall's roof: they stay, then
                    who[-2:] = [round(dx, 3), round(dy, 3)]
                break
    print("  roofs:", len(shrines), "shrines in sight; given besides:", dict(sorted(kinds.items())))
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    json.dump(dict(width=PANO_W, height=PANO_H, ppm=PPM, right=list(RIGHT), up=list(UP), dir=list(VDIR), cam_d=CAM_D,
                   water_z=WATER_Z, canal=[[-250.0, YL], [XG, YL], [XG, -230.0]], canal_w=CW,
                   landing=[XG + HC, YL + HC, LANDING[2]],      # the boat landing: its corner, and how far along the walls its foot reaches
                   barge=[round(v, 2) for v in barge_at],
                   lanes=lanes, walks=walks, idle=idle, moored=moored, dance=dict(c=[ycx, ycy], rings=[list(r) for r in rings]), koi=koi, strings=strings, garden=garden,
                   screens=screens, beacons=[list(p) for p in beacons], vents=[list(p) for p in vents], aircons=[list(p) for p in aircons], low=low, loads=loads),
              open(os.path.join(ROOT, "build", "scene.json"), "w"))
    print(f"screens {len(screens)}, beacons {len(beacons)}, vents {len(vents)}, lots {len(feet)}; {time.time() - T0:.1f}s")


build()
