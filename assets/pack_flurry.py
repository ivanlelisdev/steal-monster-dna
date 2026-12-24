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
assert {k: len(v) for k, v in groups.items()} == {"Head": 12, "Orbit": 12, "WingLeft": 7, "WingRight": 7}
for name, count in (("Soft catchlight", 2), ("Button eye", 2), ("Snowdrop", 6), ("Gleam", 6)):
    group = groups["Head" if count == 2 else "Orbit"]
    assert sum(obj.name.startswith(name) for obj in group) == count

# Reduce each surface independently so tiny highlights survive the game mesh budget.
for objects in groups.values():
    for obj in objects:
        if obj.name.startswith("Primary"):
            obj.modifiers["Plush"].levels = 1
        elif len(obj.data.vertices) > 200:
            obj.modifiers.new("Game detail", "DECIMATE").ratio = .55 if obj.name == "Powder snow" else .23
bpy.context.view_layer.update()
# Match the original 3.32-stud wingspan and hover height.
bake(assets.parent / "shared/Geometry/15.txt", groups, pivots, .55, dict.fromkeys(groups, .82))
