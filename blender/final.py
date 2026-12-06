# Renders the bake. In the open Blender it runs as render jobs that can be watched in the render window; started
# with `blender -b`, it renders one after the other and returns when all are done.
#   S  the still wallpapers' picture: rippled water      -> build/S.exr
#   A  the live scene's: the canals a flat mirror, which
#      the scene ripples itself, and the screens dark     -> build/A.exr (multilayer: beauty, depth, the four
#                                                            sign light groups, the "wet" mask)
#   B  as A, the four flicker groups of signs dark       -> build/B.exr
#   C  as A, the screens a plain white                   -> build/C.exr
# build/render.done appears when all are written (it holds "ok" or the reason it stopped).
#
#   import runpy; runpy.run_path(".../blender/final.py", init_globals={"PCT": 100, "SPP": 256})
#   blender -b amemachi.blend --python blender/city.py --python blender/final.py   (city.py first if it has changed since the blend was saved)
import bpy, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCT = globals().get("PCT", 100)
SPP = globals().get("SPP", 256)
PASSES = globals().get("PASSES", "SABC")
scene = bpy.context.scene
signs = [bpy.data.objects[kind + g] for kind in ("Signs_", "Halos_") for g in ("signA", "signB", "signC", "signD")]
lit = bpy.data.materials["M_attr"]
ripple = bpy.data.materials["M_water"].node_tree.nodes["ripple"].outputs[0]
stills_only = bpy.data.objects["StillsOnly"]      # the people, cabs and screen pictures of the still wallpapers
screens_live = bpy.data.objects["ScreensLive"]    # the screens as plain white panels: pass C only
hung = bpy.data.objects["Lanterns"]               # the lanterns on their strings: the live scene hangs its own, so its
                                                  # bake keeps their light and their reflections but not the sight of them
loads = bpy.data.objects["Loads"]                 # and the boxes on the cranes' hooks, likewise: their shadows, not the sight
done_file = os.path.join(ROOT, "build", "render.done")
state = {"i": 0}


def unlit():
    m = bpy.data.materials.get("M_attr_off")
    if m:
        bpy.data.materials.remove(m)      # M_attr may have changed since the last bake
    m = lit.copy()
    m.name = "M_attr_off"
    for n in m.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            for link in list(n.inputs["Emission Color"].links):
                m.node_tree.links.remove(link)
            n.inputs["Emission Strength"].default_value = 0.0
    return m


def setup(which):
    r = scene.render
    r.resolution_percentage, scene.cycles.samples, r.use_border = PCT, SPP, False
    layers = which == "A"
    s = r.image_settings
    if hasattr(s, "media_type"):
        s.media_type = "MULTI_LAYER_IMAGE" if layers else "IMAGE"
    s.file_format = "OPEN_EXR_MULTILAYER" if layers else "OPEN_EXR"
    s.color_depth, s.exr_codec = "16", "ZIP"
    r.filepath = os.path.join(ROOT, "build", which + ".exr")
    ripple.default_value = 1.0 if which == "S" else 0.0
    stills_only.hide_render = which != "S"
    screens_live.hide_render = which != "C"
    hung.visible_camera = loads.visible_camera = which == "S"
    dark = unlit() if which == "B" else None
    for ob in signs:
        ob.data.materials[0] = dark or lit


def finish(why):      # on the main thread only
    for ob in signs:
        ob.data.materials[0] = lit
    ripple.default_value = 1.0
    stills_only.hide_render = False
    screens_live.hide_render = False
    hung.visible_camera = loads.visible_camera = True
    for h, f in ((bpy.app.handlers.render_complete, complete), (bpy.app.handlers.render_cancel, cancel)):
        if f in h:
            h.remove(f)
    open(done_file, "w").write(why)


def kick():
    setup(PASSES[state["i"]])
    try:
        with bpy.context.temp_override(window=bpy.context.window_manager.windows[0]):
            bpy.ops.render.render("INVOKE_DEFAULT", write_still=True)
    except Exception as e:
        finish(f"could not start: {e}")
    return None


# The render handlers are called on the render job's thread. Changing the scene from there crashes Blender,
# so they only hand over to a timer, which runs on the main thread.
def later(what):
    bpy.app.timers.register(lambda: what() and None, first_interval=1.0)


def complete(*_):
    state["i"] += 1
    if state["i"] < len(PASSES):
        bpy.app.timers.register(kick, first_interval=1.0)
    else:
        later(lambda: finish("ok"))


def cancel(*_):
    later(lambda: finish("cancelled"))


if os.path.exists(done_file):
    os.remove(done_file)
if bpy.app.background:
    for which in PASSES:
        setup(which)
        bpy.ops.render.render(write_still=True)
    finish("ok")
else:
    bpy.app.handlers.render_complete.append(complete)
    bpy.app.handlers.render_cancel.append(cancel)
    bpy.app.timers.register(kick, first_interval=0.2)
