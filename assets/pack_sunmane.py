"""Preserve Sunmane's sculpt, including the mane and mouth as one rigid head."""
from pathlib import Path
import bpy
from pack_sculpt import bake

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "Sunmane.blend"))
root = bpy.data.objects["Sunmane"]
groups, pivots = {}, {}
for joint in root.children_recursive:
    if joint.type == "EMPTY":
        x, y, z = joint.matrix_world.translation
        pivots[joint.name] = (-x, z, y)
        groups[joint.name] = [obj for obj in joint.children if obj.type == "MESH"]
assert set(groups) == {"Head", "Body", "Tail", "Left", "Right", "RearLeft", "RearRight"}
assert sum(map(len, groups.values())) == 113
bake(assets.parent / "shared/Geometry/6.txt", groups, pivots, 3.5486 / 5.2665, {})
