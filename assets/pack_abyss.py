"""Pack the rigged hybrid, keeping the original 11-module animation contract."""
from math import pi
from pathlib import Path
import bpy
from pack_atlas import export_atlas

assert bpy.app.background
assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "AbyssStudio/AbyssDrake.blend"))
root = bpy.data.objects["AbyssDrake"]
assert root["species"] == 37
root.rotation_euler.z = -pi / 2
bpy.context.scene.frame_set(1)
groups, pivots = {}, {}
# The atlas already carries a scalar gradient channel for this species.
for mat in bpy.data.materials:
    if mat.use_nodes:
        for node in mat.node_tree.nodes:
            if node.type == "ATTRIBUTE" and node.attribute_name == "Depth":
                node.attribute_name = "GillDepth"

for obj in root.children:
    key = obj.vertex_groups[0].name
    if obj.name == "Mantle":
        name, key = "Body", "Spine"
    elif obj.name == "Pharynx":
        name, key = "Throat", "Jaw"
    elif obj.name == "Riptide" or key in ("Tail.2", "Fluke"):
        name, key = "Tail", "Tail.1"
    elif key in ("Spine", "Neck"):
        name = "Back"
        key = "Spine"
    elif key.endswith((".L", ".R")):
        fore = "Fore" in key
        name = ("Arm" if fore else "Rear") + ("Left" if key.endswith(".L") else "Right")
        key = ("UpperFore" if fore else "UpperHind") + key[-2:]
    else:
        assert key in ("Head", "Jaw", "Venom"), key
        name = key
    x, y, z = root.matrix_world @ root.data.bones[key].head_local
    pivots[name] = (-x, z, y)
    groups.setdefault(name, []).append(obj)
    if "Depth" in obj.data.attributes:
        obj.data.attributes["Depth"].name = "GillDepth"
    for mod in obj.modifiers:
        if mod.type == "BEVEL":
            mod.segments = 1
    detail = obj.name.split(".")[0].endswith(("spark", "fleck", "glint", "streak", "ray", "keel"))
    obj.modifiers.new("Mobile", "DECIMATE").ratio = .24 if detail else .62

pivots["Throat"] = (0, .69 * 3.55, -.69 * 1.115 * 1.75)
assert len(groups) == 11
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
def heights(objs):
    return ((o.matrix_world @ v.co).z for o in objs for v in o.evaluated_get(graph).data.vertices)

height = max(heights(root.children))
scale = 3.823 / height
assert 4.6 < height < 4.7
offsets = {name: -scale * min(heights(groups[name])) for name in ("ArmLeft", "ArmRight", "RearLeft", "RearRight")}
assert max(map(abs, offsets.values())) < .01
export_atlas(assets.parent / "shared/Geometry/37.txt", "Abyss", groups, pivots, scale, offsets)
