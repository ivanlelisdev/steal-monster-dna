"""Export closed Sand Colossus with the Blender jaw hinge and articulated limbs."""
from pathlib import Path
import bpy
from pack_atlas import export_atlas

if not bpy.app.background:
    raise RuntimeError("Run in a separate background process")

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "SandColossus.blend"))
bpy.context.scene.frame_set(1)
root = bpy.data.objects["Sand Colossus"]
assert root["species"] == 32 and bpy.data.objects["Jaw"].parent.name == "Head"
groups, pivots = {}, {}
graph = bpy.context.evaluated_depsgraph_get()
budgets = {
    "Solar disk": 300, "Sun ray": 64, "Outer corona": 72,
    "Bracer": 230, "Cuff": 185, "Cuff tile": 80, "Golden strut": 48, "Inlaid band": 38,
    "Knuckle": 155, "Mantle": 225, "Shoulder guard": 195, "Shoulder": 170,
    "Hand": 168, "Upper arm": 155, "Heel": 160, "Toe": 88,
    "Cranium": 210, "Eye": 135, "Pupil": 54, "Nostril": 48, "Canine": 65,
    "Glint": 60, "Thorax": 200, "Chin": 155, "Muzzle": 155,
}
for joint in root.children_recursive:
    if joint.type != "EMPTY":
        continue
    x, y, z = joint.matrix_world.translation
    pivots[joint.name] = (-x, z, y)
    groups[joint.name] = [obj for obj in joint.children if obj.type == "MESH"]
    for obj in groups[joint.name]:
        for mod in obj.modifiers:
            if mod.type == "BEVEL":
                mod.segments = 2
                if obj.name == "Nose":
                    # Keep the tiny nose corners distinct after coordinate quantization.
                    mod.width = .018
bpy.context.view_layer.update()
for objects in groups.values():
    for obj in objects:
        count = len(obj.evaluated_get(graph).data.loop_triangles)
        target = budgets.get(obj.name.split(".")[0], 118)
        obj.modifiers.new("Game mesh", "DECIMATE").ratio = min(1, target / count)
        # Recompute face weighting on the final bevels, after simplification.
        if obj.modifiers.get("Face weighting"):
            obj.modifiers.move(len(obj.modifiers) - 1, len(obj.modifiers) - 2)

assert set(groups) == {"Body", "Head", "Jaw", "Back", "ArmLeft", "ArmRight", "RearLeft", "RearRight"}
bpy.context.view_layer.update()
offsets = {}
for name in ("ArmLeft", "ArmRight", "RearLeft", "RearRight"):
    minimum = min((obj.matrix_world @ v.co).z for obj in groups[name]
                  for v in obj.evaluated_get(graph).data.vertices)
    offsets[name] = -minimum
height = max((obj.matrix_world @ v.co).z for obj in groups["Back"]
             for v in obj.evaluated_get(graph).data.vertices)
export_atlas(assets.parent / "shared/Geometry/32.txt", "Colossus", groups, pivots, 3.823 / height,
             {name: dz * 3.823 / height for name, dz in offsets.items()})
