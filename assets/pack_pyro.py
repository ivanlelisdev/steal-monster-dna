"""Bake the neutral Pyro Drake at companion scale with articulated wing and jaw pivots."""
import math
from pathlib import Path
import bpy
from pack_atlas import export_atlas

assert bpy.app.background
assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "PyroStudio/PyroDrake.blend"))
rig = bpy.data.objects["PyroDrake"]
assert rig["species"] == 22
rig.rotation_euler.z = -math.pi / 2
bpy.context.scene.frame_set(1)
groups, pivots = {}, {}
for ob in rig.children:
    key = ob.vertex_groups[0].name
    side = "Left" if key.endswith(".L") else "Right"
    if key.startswith(("Fan", "Armwing")):
        name, key = "Wing" + side, "Armwing" + key[-2:]
    elif key.startswith(("Upper", "Lower", "Foot")):
        fore = "Fore" in key
        name = side if fore else "Rear" + side
        key = ("UpperFore" if fore else "UpperHind") + key[-2:]
    elif key.startswith("Tail") or ob.name == "Ember whip":
        name, key = "Tail", "Tail.1"
    elif key in ("Neck", "Spine"):
        name, key = "Body", "Spine"
    else:
        assert key in ("Head", "Jaw")
        name = "Throat" if ob.name == "Gullet" else key
    x, y, z = rig.matrix_world @ rig.data.bones[key].head_local
    pivots[name] = (-x, z, y)
    groups.setdefault(name, []).append(ob)
    for mod in ob.modifiers:
        if mod.type == "BEVEL":
            mod.segments = 1
    # Feed the original membrane ramp through pack_atlas's retained color channel.
    if ob.data.attributes.get("Heat"):
        flame = ob.data.color_attributes.new("Flame", "FLOAT_COLOR", "POINT")
        for v, t in zip(flame.data, ob.data.attributes["Heat"].data):
            v.color = (t.value, t.value, t.value, 1)

tree = bpy.data.materials["Fire"].node_tree
heat = next(n for n in tree.nodes if n.type == "ATTRIBUTE" and n.attribute_name == "Heat")
heat.attribute_name = "Flame"
# Scalar heat can exceed 1 at the brightest wing tips; the source ramp clamps it.
assert len(groups) == 11 and pivots["WingLeft"][0] < 0 < pivots["WingRight"][0]
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
height = max(v.co.z for o in rig.children for v in o.evaluated_get(dg).data.vertices)
assert .82 < height < .85
pivots["Throat"] = (0, 4.231 * .165, -2.102 * .165)
for leg in ("Left", "Right", "RearLeft", "RearRight"):
    assert abs(min(v.co.z for o in groups[leg] for v in o.evaluated_get(dg).data.vertices)) < .0001
export_atlas(assets.parent / "shared/Geometry/22.txt", "Pyro", groups, pivots, 4.35 / height, {})
