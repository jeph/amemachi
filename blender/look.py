# The look shared by every district: the isometric view, palettes, small props, materials.
import importlib
import kit

importlib.reload(kit)
from kit import *

# --- the view: true isometric, 22 px a metre, the world origin at the seam ----------------------
PANO_W, PANO_H, PPM = 7680, 2160, 22.0
WM, HM = PANO_W / PPM, PANO_H / PPM
EL = math.atan(1 / math.sqrt(2))
CE, SE, R2 = math.cos(EL), math.sin(EL), math.sqrt(2)
VDIR = Vector((CE / R2, CE / R2, -SE))
RIGHT = Vector((1, -1, 0)).normalized()
UP = RIGHT.cross(VDIR)
FH = 3.3          # a storey
CW, QW = 24.0, 9.0  # canal and quay widths
MH = 13.0          # a megatower's half width
WATER_Z = -2.2
NX, NY = (-1.0, 0.0), (0.0, -1.0)   # the two facade normals the camera sees


def scr(x, y, z=0.0):
    p = Vector((x, y, z))
    return p.dot(RIGHT), p.dot(UP)


def snap(v, q=2.0):
    return round(v / q) * q


WALLS = [
    [(0.06, 0.07, 0.20), (0.09, 0.10, 0.28), (0.04, 0.05, 0.14)],   # indigo
    [(0.14, 0.06, 0.22), (0.20, 0.09, 0.28), (0.09, 0.04, 0.15)],   # violet
    [(0.03, 0.15, 0.19), (0.05, 0.22, 0.25), (0.02, 0.10, 0.13)],   # teal
    [(0.10, 0.12, 0.16), (0.15, 0.17, 0.22), (0.07, 0.08, 0.11)],   # slate
    [(0.22, 0.06, 0.13), (0.30, 0.10, 0.18), (0.14, 0.04, 0.09)],   # plum
    [(0.25, 0.09, 0.05), (0.33, 0.14, 0.07), (0.16, 0.06, 0.04)],   # rust
    [(0.32, 0.27, 0.20), (0.40, 0.34, 0.26), (0.22, 0.18, 0.14)],   # cream
    [(0.07, 0.20, 0.14), (0.10, 0.27, 0.19), (0.05, 0.13, 0.10)],   # jade
    [(0.30, 0.20, 0.04), (0.38, 0.26, 0.06), (0.20, 0.13, 0.03)],   # mustard
]
WALL_W = [5, 5, 4, 4, 3, 2, 2, 2, 1]
BRIGHT = [(0.55, 0.05, 0.08), (0.05, 0.3, 0.5), (0.6, 0.42, 0.05), (0.08, 0.4, 0.25), (0.55, 0.15, 0.4), (0.5, 0.5, 0.52),
          (0.03, 0.03, 0.04), (0.6, 0.25, 0.05)]
RED = (0.55, 0.03, 0.03, 1)
WOOD = (0.16, 0.08, 0.04, 1)
STONE = (0.16, 0.17, 0.2, 1)
METAL = (0.2, 0.21, 0.24, 1)
SKIN = [(0.75, 0.55, 0.42), (0.6, 0.42, 0.3), (0.82, 0.65, 0.52)]


def c4(c, k=1.0):
    return (c[0] * k, c[1] * k, c[2] * k, 1)


def beam(mb, p0, p1, t, **attr):
    """A square bar from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    if d.length < 1e-6:
        return
    d.normalize()
    a = Z.cross(d)
    if a.length < 1e-4:
        a = Vector((1, 0, 0))
    a.normalize()
    b = d.cross(a)
    vs = [tuple(q + a * sa * t / 2 + b * sb * t / 2) for q in (p0, p1) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    mb.add(vs, BOXF, **attr)


def rot(yaw, x, y):
    c, s = math.cos(yaw), math.sin(yaw)
    return x * c - y * s, x * s + y * c


def lbox(mb, o, yaw, c, size, taper=(1, 1), **attr):
    """A box placed in a prop's own frame: o is the prop's origin, c its local centre (z = base)."""
    x, y = rot(yaw, c[0], c[1])
    mb.box((o[0] + x, o[1] + y, o[2] + c[2]), size, yaw, taper, **attr)


def blob(mb, c, r, **attr):
    mb.lathe((c[0], c[1], c[2] - r), [(r * 0.45, 0), (r * 0.95, r * 0.5), (r, r), (r * 0.9, r * 1.5), (r * 0.4, r * 2)], n=7, **attr)


LANTERN = [(0.3, 0.0), (0.8, 0.3), (1.0, 0.9), (0.8, 1.5), (0.3, 1.8)]


def lantern(mb, p, s=0.35, c=(1, 0.2, 0.03), k=13):
    """A paper lantern hanging from p."""
    mb.lathe((p[0], p[1], p[2] - 1.8 * s), [(r * s, z * s) for r, z in LANTERN], n=8, col=(0.5, 0.05, 0.02, 1), emit=sc(c, k))


def lantern_string(mb, a, b, sag, n, c=(1, 0.2, 0.03), s=0.35):
    """Lanterns on a wire slung from a to b. Returns the string as the live scene is told it (scene.json, "strings"):
    it hangs its own there, to sway."""
    a, b = Vector(a), Vector(b)
    prev = None
    for i in range(n + 1):
        f = i / n
        p = a.lerp(b, f) - Z * sag * (1 - (2 * f - 1) ** 2)
        if prev is not None:
            beam(mb, prev, p, 0.06, col=DARK, emit=OFF)
        if 0 < i < n:
            lantern(mb, p, s, c)
        prev = p
    return [round(v, 3) for v in (*a, *b, sag, n, *c, s)]


# ------------------------------------------------------------------------------------------------
def make_materials():
    M = {}

    # walls: a crisp grid of chunky framed windows, lit per cell, laid out per chunk from attributes
    m, g = new_mat("M_building")
    geo = g.n("ShaderNodeNewGeometry")
    P = g.n("ShaderNodeSeparateXYZ"); g.link(geo.outputs["Position"], P.inputs[0])
    N = g.n("ShaderNodeSeparateXYZ"); g.link(geo.outputs["True Normal"], N.inputs[0])
    px, py, pz = P.outputs
    nx, ny, nz = N.outputs
    bp, bq, bo = g.sep(g.attr("bp")), g.sep(g.attr("bq")), g.sep(g.attr("bo"))
    rand, litf, style = bp[0], bp[1], bp[2]
    isy = g.m("GREATER_THAN", g.m("ABSOLUTE", ny), 0.5)      # a face that runs along X
    u = g.mix(isy, g.m("SUBTRACT", py, bo[1]), g.m("SUBTRACT", px, bo[0]))
    ww = g.mix(isy, bq[1], bq[0])
    # A face that looks into an alley (city.py, stack): `ba` has how high the building across it stands, for the face
    # that looks down X and the one that looks down Y, and the widths of the two gaps. The light of the streets gets into an
    # alley only from above and from its mouth, so its wall is a little darker the further down and the further in;
    # what shows it is its own windows: rather fewer of them lit than on a street, each as bright as any, and each
    # throwing its light on the wall round it. `lane`: how far down in an alley, 0 to 1 over a depth of one and a half
    # widths; `dark`: that, and how far in from the mouth as well (a back lane, seen in slivers between the buildings
    # before it, is as deep in as it gets all along).
    ba = g.sep(g.attr("ba"))
    gapy = g.m("FLOOR", g.m("ADD", g.m("DIVIDE", ba[2], 64.0), 0.002))
    gapx = g.m("SUBTRACT", ba[2], g.m("MULTIPLY", gapy, 64.0))
    unit = lambda x: g.m("MINIMUM", g.m("MAXIMUM", x, 0.0), 1.0)

    def down(facing, top, gap4):
        gap = g.m("MAXIMUM", g.m("DIVIDE", gap4, 4.0), 0.5)
        return g.m("MULTIPLY", g.m("MULTIPLY", facing, g.m("GREATER_THAN", gap4, 0.5)), unit(g.m("DIVIDE", g.m("SUBTRACT", top, pz), g.m("MULTIPLY", gap, 1.5)))), gap

    lanex, gap = down(g.m("LESS_THAN", nx, -0.5), ba[0], gapx)
    laney, _ = down(g.m("LESS_THAN", ny, -0.5), ba[1], gapy)
    lane = g.m("MAXIMUM", lanex, laney)
    dark = g.m("MAXIMUM", g.m("MULTIPLY", lanex, unit(g.m("DIVIDE", u, gap))), g.m("MULTIPLY", laney, 0.7))
    cu, cv = g.m("DIVIDE", u, ww), g.m("DIVIDE", pz, FH)
    fu, fv = g.m("FLOOR", cu), g.m("FLOOR", cv)
    fru, frv = g.m("SUBTRACT", cu, fu), g.m("SUBTRACT", cv, fv)
    wn = g.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    g.link(g.comb(g.m("ADD", fu, g.m("MULTIPLY", isy, 31.0)), fv, g.m("MULTIPLY", rand, 913.0)), wn.inputs["Vector"])
    wc = g.sep(wn.outputs["Color"])
    lit = g.m("LESS_THAN", wn.outputs["Value"], g.m("MULTIPLY", litf, g.m("SUBTRACT", 1.0, g.m("MULTIPLY", lane, 0.2))))

    def band(x, lo, hi):
        return g.m("MULTIPLY", g.m("GREATER_THAN", x, lo), g.m("LESS_THAN", x, hi))

    ribbon = style
    in_u = g.m("MAXIMUM", band(fru, 0.2, 0.8), ribbon)
    glass = g.m("MULTIPLY", in_u, band(frv, 0.26, 0.8))
    frame = g.m("MULTIPLY", g.m("MAXIMUM", band(fru, 0.13, 0.87), ribbon), band(frv, 0.19, 0.87))
    mull = g.m("MAXIMUM", band(fru, 0.475, 0.525), g.m("MULTIPLY", band(frv, 0.5, 0.54), g.m("LESS_THAN", wc[2], 0.5)))
    mull = g.m("MAXIMUM", mull, g.m("MULTIPLY", ribbon, g.m("LESS_THAN", fru, 0.06)))
    wall_face = g.m("MULTIPLY", g.m("LESS_THAN", g.m("ABSOLUTE", nz), 0.5), g.m("GREATER_THAN", pz, FH))
    # a wall hard against the next building has no windows as far up as that one stands (city.py, stack): the two
    # counts of storeys, for the face that looks down X and the one that looks down Y, ride together in bo.z
    shy = g.m("FLOOR", g.m("ADD", g.m("DIVIDE", bo[2], 256.0), 0.002))
    shx = g.m("SUBTRACT", bo[2], g.m("MULTIPLY", shy, 256.0))
    shut = g.m("MAXIMUM", g.m("MULTIPLY", g.m("LESS_THAN", nx, -0.5), g.m("LESS_THAN", cv, g.m("SUBTRACT", shx, 0.01))),
               g.m("MULTIPLY", g.m("LESS_THAN", ny, -0.5), g.m("LESS_THAN", cv, g.m("SUBTRACT", shy, 0.01))))
    wall_face = g.m("MULTIPLY", wall_face, g.m("SUBTRACT", 1.0, shut))
    glass = g.m("MULTIPLY", g.m("MULTIPLY", glass, g.m("SUBTRACT", 1.0, mull)), wall_face)
    frame = g.m("MULTIPLY", frame, wall_face)
    # window colour: the chunk's own tone, with strays
    pal = g.n("ShaderNodeValToRGB")
    pal.color_ramp.interpolation = "CONSTANT"
    stops = [(0.0, (1.0, 0.66, 0.28)), (0.34, (1.0, 0.80, 0.50)), (0.5, (0.35, 0.90, 1.0)), (0.66, (1.0, 0.33, 0.62)),
             (0.8, (0.62, 0.45, 1.0)), (0.9, (0.82, 0.92, 1.0))]
    els = pal.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[1][0], (*stops[1][1], 1)
    for pos, col in stops[2:]:
        els.new(pos).color = (*col, 1)
    stray = g.m("LESS_THAN", wc[0], 0.22)
    g.link(g.mix(stray, bq[2], wc[1]), pal.inputs[0])
    # the lower part of some lit windows is shaded, like a blind half down; some have curtains drawn at the sides;
    # every room is brightest under its lamp
    blind = g.m("MULTIPLY", g.m("LESS_THAN", wc[2], 0.3), g.m("GREATER_THAN", frv, 0.55))
    curtain = g.m("MULTIPLY", g.m("GREATER_THAN", wc[0], 0.6), g.m("SUBTRACT", 1.0, band(fru, 0.31, 0.69)))
    inten = g.m("MULTIPLY", g.m("ADD", 2.4, g.m("MULTIPLY", wc[1], 3.6)), g.m("SUBTRACT", 1.0, g.m("MULTIPLY", blind, 0.6)))
    inten = g.m("MULTIPLY", inten, g.m("SUBTRACT", 1.0, g.m("MULTIPLY", curtain, 0.5)))
    inten = g.m("MULTIPLY", inten, g.m("ADD", 0.62, g.m("MULTIPLY", frv, 0.7)))
    # the light a lit window throws on an alley's wall: its own colour, strongest at the frame, gone 0.7 m from the glass
    off_u = g.m("MULTIPLY", g.m("MULTIPLY", g.m("MAXIMUM", g.m("SUBTRACT", g.m("ABSOLUTE", g.m("SUBTRACT", fru, 0.5)), 0.3), 0.0), ww), g.m("SUBTRACT", 1.0, ribbon))
    off_v = g.m("MULTIPLY", g.m("MAXIMUM", g.m("SUBTRACT", g.m("ABSOLUTE", g.m("SUBTRACT", frv, 0.53)), 0.27), 0.0), FH)
    near = unit(g.m("SUBTRACT", 1.0, g.m("DIVIDE", g.m("SQRT", g.m("ADD", g.m("MULTIPLY", off_u, off_u), g.m("MULTIPLY", off_v, off_v))), 0.7)))
    spill = g.m("MULTIPLY", g.m("MULTIPLY", g.m("MULTIPLY", lit, wall_face), g.m("MULTIPLY", lane, g.m("SUBTRACT", 1.0, glass))),
                g.m("MULTIPLY", g.m("MULTIPLY", near, near), g.m("MULTIPLY", g.m("ADD", 2.4, g.m("MULTIPLY", wc[1], 3.6)), 0.4)))
    emit = g.m("ADD", g.m("MULTIPLY", g.m("MULTIPLY", lit, glass), inten), spill)
    # The windows that go dark and come on again while one watches (the live scene: main.js, `lamps`). Half the lit
    # windows may; the scene chooses among them. They go into a pass of their own (post.py): how much of the pixel is
    # such a window, and that times each of two numbers of the window's own, by which the scene knows one from another
    # and gives it its own hour. The numbers are steps, held at the middle of each, so that all of one window reads alike.
    # (the building's own number is cut to a step before it is hashed: read across a face it wavers in its last
    # bit, and a hash makes a different window of every waver)
    wn2 = g.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    g.link(g.comb(g.m("ADD", fu, g.m("MULTIPLY", isy, 57.0)), g.m("ADD", fv, 19.0), g.m("FLOOR", g.m("MULTIPLY", rand, 4096.0))), wn2.inputs["Vector"])
    w2 = g.sep(wn2.outputs["Color"])
    # (not the windows of an alley: the light on the wall round one would stay when it went)
    goes = g.m("MULTIPLY", g.m("MULTIPLY", g.m("MULTIPLY", lit, glass), g.m("LESS_THAN", w2[0], 0.5)), g.m("SUBTRACT", 1.0, g.m("GREATER_THAN", lane, 0.0)))
    stepped = lambda x, n: g.m("DIVIDE", g.m("ADD", g.m("FLOOR", g.m("MULTIPLY", x, n)), 0.5), 255.0)
    lamp = g.n("ShaderNodeOutputAOV", aov_name="lamp")
    g.link(g.comb(goes, g.m("MULTIPLY", goes, stepped(w2[1], 250.0)), g.m("MULTIPLY", goes, stepped(w2[2], 255.0))), lamp.inputs["Color"])

    def times(col, val):
        nd = g.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        nd.inputs[0].default_value = 1.0
        g.link(col, nd.inputs[6])
        g.link(g.comb(val, val, val), nd.inputs[7])
        return nd.outputs[2]

    # the wall: courses of brick on some blocks, strips of cladding on others; a seam at every floor and
    # bay; repainted patches; grime, and the streaks rain leaves
    brick = g.n("ShaderNodeTexBrick")
    brick.offset = 0.5
    for k, v in (("Scale", 1.0), ("Brick Width", 0.62), ("Row Height", 0.2), ("Mortar Size", 0.018), ("Color1", (1, 1, 1, 1)),
                 ("Color2", (0.8, 0.8, 0.8, 1)), ("Mortar", (0.5, 0.5, 0.5, 1))):
        brick.inputs[k].default_value = v
    g.link(g.comb(u, pz, 0.0), brick.inputs["Vector"])
    course = g.sep(brick.outputs["Color"])[0]
    clad = g.m("SUBTRACT", 1.0, g.m("MULTIPLY", g.m("LESS_THAN", g.m("FRACT", g.m("DIVIDE", pz, 0.55)), 0.07), 0.3))
    pattern = g.mix(g.m("LESS_THAN", rand, 0.4), g.mix(g.m("LESS_THAN", rand, 0.75), 1.0, clad), course)
    seam = g.m("SUBTRACT", 1.0, g.m("MULTIPLY", g.m("MAXIMUM", g.m("LESS_THAN", frv, 0.045), g.m("LESS_THAN", fru, 0.03)), 0.34))
    gn = g.n("ShaderNodeTexNoise", noise_dimensions="3D")
    gn.inputs["Scale"].default_value, gn.inputs["Detail"].default_value = 0.33, 3.0
    g.link(geo.outputs["Position"], gn.inputs["Vector"])
    grime = g.m("ADD", 0.66, g.m("MULTIPLY", gn.outputs[0], 0.72))
    smap = g.n("ShaderNodeMapping")
    smap.inputs["Scale"].default_value = (2.4, 2.4, 0.1)
    g.link(geo.outputs["Position"], smap.inputs[0])
    sn = g.n("ShaderNodeTexNoise", noise_dimensions="3D")
    sn.inputs["Scale"].default_value, sn.inputs["Detail"].default_value = 1.0, 2.0
    g.link(smap.outputs[0], sn.inputs["Vector"])
    streak = g.m("SUBTRACT", 1.2, g.m("MULTIPLY", sn.outputs[0], 0.5))
    patch = g.m("ADD", 0.92, g.m("MULTIPLY", wc[2], 0.16))
    plinth = g.m("SUBTRACT", 1.0, g.m("MULTIPLY", g.m("LESS_THAN", pz, 0.55), 0.4))
    side = g.m("LESS_THAN", g.m("ABSOLUTE", nz), 0.5)
    shade = g.m("MULTIPLY", g.m("MULTIPLY", g.m("MULTIPLY", pattern, seam), g.m("MULTIPLY", grime, streak)), g.m("MULTIPLY", patch, plinth))
    wall = times(g.attr("bc"), g.mix(side, 1.0, shade))
    base = g.mix(frame, wall, times(g.attr("bc"), 1.9), color=True)
    base = g.mix(glass, base, (0.01, 0.02, 0.05, 1), color=True)
    base = times(base, g.m("SUBTRACT", 1.0, g.m("MULTIPLY", dark, 0.35)))
    # relief: frames stand proud, glass sits back, the courses catch the light
    relief = g.n("ShaderNodeBump")
    relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = 0.6, 0.12
    g.link(g.m("SUBTRACT", g.m("ADD", g.m("MULTIPLY", g.m("MULTIPLY", pattern, seam), 0.35), frame), g.m("MULTIPLY", glass, 1.6)), relief.inputs["Height"])
    b = g.n("ShaderNodeBsdfPrincipled")
    g.link(base, b.inputs["Base Color"])
    g.link(g.mix(glass, g.m("ADD", 0.45, g.m("MULTIPLY", gn.outputs[0], 0.45)), 0.08), b.inputs["Roughness"])
    g.link(relief.outputs[0], b.inputs["Normal"])
    g.link(pal.outputs[0], b.inputs["Emission Color"])
    g.link(emit, b.inputs["Emission Strength"])
    g.out(b.outputs[0])
    M["building"] = m

    # props and signs: colour and emission from attributes. The colour's alpha says what the thing is made of:
    # 1 plain, 0.5 roof tiles laid in courses, 0.25 corrugated steel, 0.7 and 0.8 a deck of planks (laid across a
    # way that runs along y, along x), 0.9 flagstones. Everything is a little worn.
    m, g = new_mat("M_attr")
    an = g.n("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name="col")
    kind = an.outputs["Alpha"]
    geo = g.n("ShaderNodeNewGeometry")
    P = g.n("ShaderNodeSeparateXYZ"); g.link(geo.outputs["Position"], P.inputs[0])
    N = g.n("ShaderNodeSeparateXYZ"); g.link(geo.outputs["True Normal"], N.inputs[0])
    px, py, pz = P.outputs
    steep = g.m("LESS_THAN", g.m("ABSOLUTE", N.outputs[2]), 0.97)
    tiled = g.m("MULTIPLY", g.m("MULTIPLY", g.m("GREATER_THAN", kind, 0.4), g.m("LESS_THAN", kind, 0.6)), steep)
    steel = g.m("MULTIPLY", g.m("LESS_THAN", kind, 0.35), g.m("LESS_THAN", g.m("ABSOLUTE", N.outputs[2]), 0.5))
    diag = g.m("ADD", px, py)
    row = g.m("LESS_THAN", g.m("FRACT", g.m("DIVIDE", pz, 0.3)), 0.28)
    joint = g.m("LESS_THAN", g.m("FRACT", g.m("DIVIDE", diag, 0.46)), 0.14)
    rib = g.m("LESS_THAN", g.m("FRACT", g.m("DIVIDE", diag, 0.32)), 0.5)
    made = lambda code: g.m("LESS_THAN", g.m("ABSOLUTE", g.m("SUBTRACT", kind, code)), 0.04)
    lot = lambda i: g.m("FRACT", g.m("MULTIPLY", g.m("SINE", g.m("MULTIPLY", i, 12.9898)), 43758.5453))      # a number of its own for the i-th of anything
    wood_y, wood_x, stone = made(0.7), made(0.8), made(0.9)
    wood = g.m("ADD", wood_y, wood_x)
    along = g.m("DIVIDE", g.m("ADD", g.m("MULTIPLY", py, wood_y), g.m("MULTIPLY", px, wood_x)), 0.55)        # planks 55 cm wide, a dark gap between
    gap = g.m("MULTIPLY", wood, g.m("LESS_THAN", g.m("FRACT", along), 0.11))
    course = g.m("DIVIDE", py, 0.7)                                                                          # flags 90 by 70, each course half a flag along from the last
    flag = g.m("ADD", g.m("DIVIDE", px, 0.9), g.m("MULTIPLY", g.m("FLOOR", course), 0.5))
    seam = g.m("MULTIPLY", stone, g.m("MAXIMUM", g.m("LESS_THAN", g.m("FRACT", flag), 0.07), g.m("LESS_THAN", g.m("FRACT", course), 0.09)))
    lines = g.m("MULTIPLY", g.m("SUBTRACT", 1.0, g.m("MULTIPLY", g.m("MULTIPLY", tiled, g.m("MAXIMUM", row, joint)), 0.34)),
                g.m("SUBTRACT", 1.0, g.m("MULTIPLY", g.m("MULTIPLY", steel, rib), 0.22)))
    lines = g.m("MULTIPLY", lines, g.m("SUBTRACT", 1.0, g.m("ADD", g.m("MULTIPLY", gap, 0.5), g.m("MULTIPLY", seam, 0.42))))
    # and no two planks, no two flags, quite the one colour
    each = g.m("ADD", g.m("MULTIPLY", wood, g.m("SUBTRACT", g.m("MULTIPLY", lot(g.m("FLOOR", along)), 0.5), 0.25)),
               g.m("MULTIPLY", stone, g.m("SUBTRACT", g.m("MULTIPLY", lot(g.m("ADD", g.m("FLOOR", flag), g.m("MULTIPLY", g.m("FLOOR", course), 57.0))), 0.3), 0.15)))
    wn = g.n("ShaderNodeTexNoise", noise_dimensions="3D")
    wn.inputs["Scale"].default_value, wn.inputs["Detail"].default_value = 0.9, 3.0
    g.link(geo.outputs["Position"], wn.inputs["Vector"])
    wear = g.m("ADD", 0.78, g.m("MULTIPLY", wn.outputs[0], 0.44))
    tone = g.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    tone.inputs[0].default_value = 1.0
    g.link(an.outputs["Color"], tone.inputs[6])
    shade = g.m("MULTIPLY", g.m("MULTIPLY", lines, wear), g.m("ADD", 1.0, each))
    g.link(g.comb(shade, shade, shade), tone.inputs[7])
    relief = g.n("ShaderNodeBump")
    relief.inputs["Strength"].default_value, relief.inputs["Distance"].default_value = 0.7, 0.06
    g.link(lines, relief.inputs["Height"])
    b = g.n("ShaderNodeBsdfPrincipled")
    g.link(tone.outputs[2], b.inputs["Base Color"])
    g.link(g.attr("emit"), b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    g.link(g.m("ADD", 0.32, g.m("MULTIPLY", wn.outputs[0], 0.4)), b.inputs["Roughness"])
    g.link(relief.outputs[0], b.inputs["Normal"])
    g.out(b.outputs[0])
    M["attr"] = m

    # paving laid over the ground: roads, plazas, yards. Coloured from attributes, wet like the stone
    m, g = new_mat("M_slab")
    geo = g.n("ShaderNodeNewGeometry")
    n1 = g.n("ShaderNodeTexNoise", noise_dimensions="3D")
    n1.inputs["Scale"].default_value = 0.13
    n1.inputs["Detail"].default_value = 3.0
    g.link(geo.outputs["Position"], n1.inputs["Vector"])
    pr = g.n("ShaderNodeMapRange")
    g.link(n1.outputs[0], pr.inputs[0])
    pr.inputs[1].default_value, pr.inputs[2].default_value = 0.5, 0.6
    up = g.n("ShaderNodeSeparateXYZ"); g.link(geo.outputs["True Normal"], up.inputs[0])
    puddle = g.m("MULTIPLY", pr.outputs[0], g.m("GREATER_THAN", up.outputs[2], 0.9))
    b = g.n("ShaderNodeBsdfPrincipled")
    g.link(g.mix(puddle, g.attr("col"), (0.3, 0.34, 0.46, 1), color=True), b.inputs["Base Color"])
    g.link(g.attr("emit"), b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    g.link(g.mix(puddle, 0.3, 0.03), b.inputs["Roughness"])
    g.link(g.m("MULTIPLY", puddle, 0.85), b.inputs["Metallic"])
    g.out(b.outputs[0])
    a = g.n("ShaderNodeOutputAOV", aov_name="wet")
    g.link(g.m("MULTIPLY", puddle, 0.5), a.inputs["Value"])
    M["slab"] = m

    # wet stone paving: square tiles, puddles that mirror the signs
    m, g = new_mat("M_ground")
    geo = g.n("ShaderNodeNewGeometry")
    brick = g.n("ShaderNodeTexBrick")
    brick.offset = 0.0
    brick.inputs["Scale"].default_value = 1.0
    brick.inputs["Brick Width"].default_value = 2.0
    brick.inputs["Row Height"].default_value = 2.0
    brick.inputs["Mortar Size"].default_value = 0.035
    brick.inputs["Color1"].default_value = (0.14, 0.15, 0.2, 1)
    brick.inputs["Color2"].default_value = (0.1, 0.11, 0.15, 1)
    brick.inputs["Mortar"].default_value = (0.02, 0.022, 0.03, 1)
    g.link(geo.outputs["Position"], brick.inputs["Vector"])
    n1 = g.n("ShaderNodeTexNoise", noise_dimensions="3D")
    n1.inputs["Scale"].default_value = 0.16
    n1.inputs["Detail"].default_value = 3.0
    g.link(geo.outputs["Position"], n1.inputs["Vector"])
    pr = g.n("ShaderNodeMapRange")
    g.link(n1.outputs[0], pr.inputs[0])
    pr.inputs[1].default_value, pr.inputs[2].default_value = 0.5, 0.6
    puddle = pr.outputs[0]
    b = g.n("ShaderNodeBsdfPrincipled")
    g.link(g.mix(puddle, brick.outputs["Color"], (0.3, 0.34, 0.46, 1), color=True), b.inputs["Base Color"])
    g.link(g.mix(puddle, 0.32, 0.03), b.inputs["Roughness"])
    g.link(g.m("MULTIPLY", puddle, 0.85), b.inputs["Metallic"])
    g.out(b.outputs[0])
    a = g.n("ShaderNodeOutputAOV", aov_name="wet")
    g.link(g.m("MULTIPLY", puddle, 0.5), a.inputs["Value"])
    M["ground"] = m

    # the canal: a tinted mirror. The node named "ripple" is how rough its surface is: 1 for the still wallpapers,
    # where the neon smears down it; 0 for the live scene's bake, which ripples the mirror itself (final.py)
    m, g = new_mat("M_water")
    geo = g.n("ShaderNodeNewGeometry")
    mp = g.n("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(45))
    mp.inputs["Scale"].default_value = (1.0, 0.28, 1.0)
    g.link(geo.outputs["Position"], mp.inputs[0])
    n2 = g.n("ShaderNodeTexNoise", noise_dimensions="3D")
    n2.inputs["Scale"].default_value = 1.1
    n2.inputs["Detail"].default_value = 2.5
    g.link(mp.outputs[0], n2.inputs["Vector"])
    bump = g.n("ShaderNodeBump")
    g.link(n2.outputs[0], bump.inputs["Height"])
    ripple = g.n("ShaderNodeValue", name="ripple")
    ripple.outputs[0].default_value = 1.0
    g.link(g.m("MULTIPLY", ripple.outputs[0], 0.1), bump.inputs["Strength"])
    bump.inputs["Distance"].default_value = 0.4
    b = g.n("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.42, 0.52, 0.6, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.035
    g.link(bump.outputs[0], b.inputs["Normal"])
    g.out(b.outputs[0])
    a = g.n("ShaderNodeOutputAOV", aov_name="wet")
    a.inputs["Value"].default_value = 1.0
    M["water"] = m
    return M


