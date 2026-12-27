"""Export closed Frost Titan with the Blender jaw hinge and articulated limbs."""
from pathlib import Path
import bpy
from pack_atlas import export_atlas

if not bpy.app.background:
    raise RuntimeError("Run in a separate background process")

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "FrostTitan.blend"))
bpy.context.scene.frame_set(1)
root = bpy.data.objects["Frost Titan"]
assert root["species"] == 33 and bpy.data.objects["Jaw"].parent.name == "Head"
groups, pivots = {}, {}
graph = bpy.context.evaluated_depsgraph_get()
budgets = {
    "Frost lock": 100, "Ice spire": 145, "Proximal knuckle": 155,
    "Folded digit": 135, "Fingertip": 110, "Opposed thumb": 180,
    "Wrist": 160, "Palm": 180, "Tongue": 135,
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
            if mod.type == "SUBSURF":
                mod.levels = 1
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

# Tongue slides forward locally as the jaw rotates during pursuit.
tongue = bpy.data.objects["Tongue"]
groups["Jaw"].remove(tongue)
groups["Tongue"] = [tongue]
pivots["Tongue"] = pivots["Jaw"]
assert set(groups) == {"Tongue", "Body", "Head", "Jaw", "Back", "ArmLeft", "ArmRight", "RearLeft", "RearRight"}
bpy.context.view_layer.update()
offsets = {}
for name in ("ArmLeft", "ArmRight", "RearLeft", "RearRight"):
    minimum = min((obj.matrix_world @ v.co).z for obj in groups[name]
                  for v in obj.evaluated_get(graph).data.vertices)
    offsets[name] = -minimum
height = max((obj.matrix_world @ v.co).z
             for objects in groups.values() for obj in objects
             for v in obj.evaluated_get(graph).data.vertices)
scale = 3.823 / height
rest = tongue.location.y
bpy.context.scene.frame_set(18)
print("Full extension (local Z)", (tongue.location.y - rest) * root.scale.y * scale, flush=True)
bpy.context.scene.frame_set(1)
export_atlas(assets.parent / "shared/Geometry/33.txt", "Frost", groups, pivots, scale,
             {name: dz * scale for name, dz in offsets.items()})
