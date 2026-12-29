"""Pack Skybeak's authored wing spread and closed bill for the companion rig."""
import math
from pathlib import Path

import bpy
from pack_atlas import export_atlas

assert bpy.app.background
assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "SkybeakStudio/Skybeak.blend"))
rig = bpy.data.objects["Skybeak"]
assert rig["species"] == 4
rig.data.pose_position = "REST"
rig.rotation_euler.z = -math.pi / 2
bpy.context.view_layer.update()
groups, pivots = {}, {}
for ob in rig.children:
    key = ob.vertex_groups[0].name
    side = "Left" if key.endswith(".L") else "Right"
    if key.startswith(("Wing", "Wrist", "Primaries")):
        name, key = "Wing" + side, "Wing" + key[-2:]
    elif key.startswith(("Hock", "Talons")):
        name, key = side, "Hock" + key[-2:]
    elif key.startswith(("Tail", "Streamer", "Tip")):
        name = key = "Tail"
    elif key in ("Head", "Jaw"):
        name = key
    else:
        assert key in ("Breast", "Spine"), key
        name, key = "Body", "Breast"
    x, y, z = rig.matrix_world @ rig.data.bones[key].head_local
    pivots[name] = (-x, z, y)
    groups.setdefault(name, []).append(ob)
    for mod in ob.modifiers:
        if mod.type == "BEVEL":
            mod.segments = 1
assert len(groups) == 8 and pivots["WingLeft"][0] < 0 < pivots["WingRight"][0]
dg = bpy.context.evaluated_depsgraph_get()
height = max(v.co.z for o in rig.children for v in o.evaluated_get(dg).data.vertices)
assert .74 < height < .76, height
export_atlas(assets.parent / "shared/Geometry/4.txt", "Skybeak", groups, pivots, 4.35 / height, {})
