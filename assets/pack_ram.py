"""Keep the horns, gold collars and eyes rigid with the skull."""
from pathlib import Path
import bpy
from pack_sculpt import bake

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "RelicRam.blend"))
groups, pivots = {}, {}
for joint in bpy.data.objects["Relic Ram"].children_recursive:
    if joint.type != "EMPTY":
        continue
    x, y, z = joint.matrix_world.translation
    name = joint.name
    if x:
        name = ("Rear" if y > 0 else "") + ("Left" if x < 0 else "Right")
    pivots[name] = (-x, z, y)
    for obj in joint.children:
        if obj.type != "MESH":
            continue
        # One saddle ornament in the source is parented to the rear leg.
        target = "Body" if obj.name.startswith(("Saddle band", "Seal")) else name
        groups.setdefault(target, []).append(obj)
        for mod in obj.modifiers:
            if mod.type == "BEVEL":
                mod.segments = 1
        if obj.name.split(".")[0] in ("Socket", "Iris", "Pupil", "Catchlight") and len(obj.data.vertices) > 64:
            obj.modifiers.new("Game detail", "DECIMATE").ratio = .35

bpy.context.view_layer.update()
assert {k: len(v) for k, v in groups.items()} == {
    "Head": 89, "Body": 12, "Left": 9, "Right": 9, "RearLeft": 8, "RearRight": 8,
}
assert sum(o.name.startswith("Horn block") for o in groups["Head"]) == 26
bake(assets.parent / "shared/Geometry/11.txt", groups, pivots, .56, {})
