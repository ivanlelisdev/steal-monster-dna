"""Export the closed-jaw Magma Dragon as rigid, separately posed Sculpt meshes."""
from pathlib import Path
import bpy
from pack_atlas import export_atlas

if not bpy.app.background:
    raise RuntimeError("Run in a separate background process")

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "MagmaDragon.blend"))
bpy.context.scene.frame_set(1)
root = bpy.data.objects["Magma Dragon"]
groups, pivots = {}, {}
graph = bpy.context.evaluated_depsgraph_get()
for joint in root.children_recursive:
    if joint.type != "EMPTY":
        continue
    name = joint.name.removeprefix("Arm")
    x, y, z = joint.matrix_world.translation
    pivots[name] = (-x, z, y)
    groups[name] = [obj for obj in joint.children if obj.type == "MESH"]
    for obj in groups[name]:
        mesh = obj.evaluated_get(graph).data
        # Preserve small details, including the eye glints and individual teeth.
        count = len(mesh.loop_triangles)
        target = max(40, min(420, count * .038))
        if obj.name.startswith(("Sunfire sail", "Axillary web")):
            target = 430
        elif obj.name.startswith("Lava seam"):
            target = 48
        obj.modifiers.new("Game mesh", "DECIMATE").ratio = min(1, target / count)
assert set(groups) == {"Body", "Left", "Right", "RearLeft", "RearRight", "Tail",
                       "Head", "Jaw", "WingLeft", "WingRight"}
assert len(groups["Jaw"]) == 11 and bpy.data.objects["Jaw"].parent.name == "Head"
bpy.context.view_layer.update()

# Preserve the original guardian height and clear the tail tip from the floor.
export_atlas(assets.parent / "shared/Geometry/34.txt", "Dragon", groups, pivots, 3.835 / 36.27, {"Tail": .019})
