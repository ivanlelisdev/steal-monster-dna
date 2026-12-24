from pathlib import Path
import bpy
from mathutils import Matrix, Vector
from pack_sculpt import bake

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "Spriglet.blend"))
pivots = {
    "Body": (0, 1.23, .57), "Head": (0, 1.42, -.56), "Tail": (0, 1.38, 1.57),
    "Left": (.57, .92, -.72), "Right": (-.57, .92, -.72),
    "RearLeft": (.57, .85, 1.13), "RearRight": (-.57, .85, 1.13),
}
groups = {name: [] for name in pivots}
for obj in bpy.data.objects["Spriglet"].children:
    name = obj.name.split(".")[0]
    center = obj.matrix_world @ obj.data.vertices[0].co
    if name in ("Foreleg", "Cloven hoof", "Hock", "Ankle"):
        group = ("Rear" if obj.location.y > 0 else "") + ("Left" if obj.location.x < 0 else "Right")
        if name == "Cloven hoof" and group.startswith("Rear"):
            # The Blender pose has level rear soles. Match the ankle before stance rotation.
            obj.rotation_euler.x = .17
    elif name in ("Tail", "Leaf", "Vein", "Stem") and center.y > 0:
        group = "Tail"
    else:
        group = "Body" if name == "Haunch" else "Head"
    groups[group].append(obj)
    if "Velvet" in obj.modifiers:
        obj.modifiers["Velvet"].levels = 1
    if len(obj.data.vertices) >= 80:
        ratio = .35 if name in ("Head", "Acorn") else .13 if len(obj.data.vertices) >= 200 else .48
        obj.modifiers.new("Game detail", "DECIMATE").ratio = ratio


assert sum(map(len, groups.values())) == 43
bpy.context.view_layer.update()
graph = bpy.context.evaluated_depsgraph_get()
offsets = {}
for joint, angle in {"Left": -.96, "Right": -.66, "RearLeft": .17, "RearRight": .17}.items():
    toes = [o.evaluated_get(graph) for o in groups[joint] if o.name.startswith("Cloven hoof")]
    assert len(toes) == 2
    _, height, depth = pivots[joint]
    stance = Matrix.Rotation(-angle, 3, "X")
    soles = [min((stance @ (o.matrix_world @ v.co - Vector((0, depth, height)))).z
                 for v in o.data.vertices) for o in toes]
    assert abs(soles[0] - soles[1]) < .001
    offsets[joint] = -min(soles) - height
bake(assets.parent / "shared/Geometry/1.txt", groups, pivots, 1, offsets)
