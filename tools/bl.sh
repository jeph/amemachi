#!/bin/bash
# Writes /tmp/bl_cmd.py for the live Blender (run it with the MCP execute tool): bl.sh build | bl.sh render <pct> <samples> <out.png> [x0 x1 y0 y1]
# (the optional numbers are a border, as fractions of the frame, rendered at <pct> scale)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
case "$1" in
build)
cat > /tmp/bl_cmd.py <<PY
import runpy, traceback, io, contextlib, bpy
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        runpy.run_path("$ROOT/blender/city.py", run_name="__main__")
    ok = True
except Exception:
    ok = False
    buf.write(traceback.format_exc())
result = {"ok": ok, "log": buf.getvalue()[-2500:]}
PY
;;
render)
cat > /tmp/bl_cmd.py <<PY
import bpy, time
sc = bpy.context.scene
r = sc.render
r.resolution_percentage = $2
sc.cycles.samples = $3
r.image_settings.file_format = "PNG"
r.filepath = "$ROOT/$4"
border = [float(v) for v in "${5:-} ${6:-} ${7:-} ${8:-}".split()]
r.use_border = r.use_crop_to_border = len(border) == 4
if r.use_border:
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = border
t = time.time()
bpy.ops.render.render(write_still=True)
r.use_border = r.use_crop_to_border = False
result = {"seconds": round(time.time() - t, 1)}
PY
;;
esac
