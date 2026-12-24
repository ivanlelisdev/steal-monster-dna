"""Keep the snowball, eyes and smile rigid. Preserve Blender wing pivots."""
from pathlib import Path
import bpy
from pack_sculpt import bake

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "FlurryPuff.blend"))
groups, pivots = {}, {}
for joint in bpy.data.objects["FlurryPuff"].children_recursive:
    if joint.type != "EMPTY":
        continue
    name = "Head" if joint.name == "Body" else joint.name
    x, y, z = joint.matrix_world.translation
    pivots[name] = (-x, z, y)
    groups[name] = [obj for obj in joint.children if obj.type == "MESH"]

assert set(groups) == {"Head", "WingLeft", "WingRight", "Orbit"}
assert len(groups["Orbit"]) == 6 and sum(map(len, groups.values())) == 45
# Match the original 3.32-stud wingspan and hover height.
bake(assets.parent / "shared/Geometry/15.txt", groups, pivots, .55, dict.fromkeys(groups, .82))
