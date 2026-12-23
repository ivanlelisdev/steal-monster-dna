"""Bind the sculpted armor to each arm and preserve the guardian's gameplay height."""
from pathlib import Path
import bpy
from pack_sculpt import bake

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "GiantGorilla.blend"))
root = bpy.data.objects["GiantGorilla"]
groups, pivots = {}, {}
for joint in root.children_recursive:
    if joint.type != "EMPTY" or joint.name.startswith(("Pauldron", "Gauntlet")):
        continue
    x, y, z = joint.matrix_world.translation
    pivots[joint.name] = (-x, z, y)
    groups[joint.name] = [obj for obj in joint.children if obj.type == "MESH"]
    if joint.name.startswith("Arm"):
        for child in joint.children:
            if child.type == "EMPTY":
                groups[joint.name].extend(child.children)
assert set(groups) == {"Body", "Back", "Head", "ArmLeft", "ArmRight", "RearLeft", "RearRight"}
assert sum(map(len, groups.values())) == 157
bake(assets.parent / "shared/Geometry/31.txt", groups, pivots, 3.823 / 5.2629, {})
