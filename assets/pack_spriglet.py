from pathlib import Path
import bpy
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
    if name in ("Foreleg", "Cloven hoof", "Hock", "Ankle", "Flank stud"):
        group = ("Rear" if obj.location.y > 0 else "") + ("Left" if obj.location.x < 0 else "Right")
    elif name in ("Tail", "Leaf", "Vein", "Stem") and center.y > 0:
        group = "Tail"
    else:
        group = "Body" if name == "Haunch" else "Head"
    groups[group].append(obj)


assert sum(len(g) for g in groups.values()) == 80
# Both hoof soles sit .867 below the joint when rotated into stance.
offsets = {g: .867 - p[1] for g, p in pivots.items() if g.endswith(("Left", "Right"))}
bake(assets.parent / "shared/Geometry/1.txt", groups, pivots, 1, offsets)
