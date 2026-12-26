"""Pack the articulated Toxic Behemoth in the closed-jaw pose."""
from pathlib import Path
import bpy
from pack_atlas import export_atlas

if not bpy.app.background:
    raise RuntimeError("Run in a separate background process")

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "ToxicBehemoth.blend"))
bpy.context.scene.frame_set(1)
root = bpy.data.objects["Toxic Behemoth"]
groups, pivots = {}, {}
graph = bpy.context.evaluated_depsgraph_get()
# Keep curvature on the bearing surfaces and face. Repeated trim is much smaller.
budgets = {
    "Premaxilla": 600, "Mandible": 420, "Crown": 300, "Neck": 180, "Skull": 220,
    "Palate": 170, "Inner gum": 180, "Cheek ridge": 140, "Supraorbital ridge": 140,
    "Nasal rim": 98, "Luminous iris": 90, "Fang": 28, "Pressure pore": 16,
    "Effervescence": 16, "Glass highlight": 24, "Braid": 24, "Feed line": 168,
    "Reactor": 120, "Cap": 116, "Hazard": 104, "Radiation": 46,
    "Mantle": 96, "Ceramic stud": 40, "Carapace": 152, "Thorax": 220,
    "Greave": 76, "Square lock": 44, "Knuckle": 46, "Split hoof": 72,
    "Deltoid": 126, "Flexor": 180, "Foot": 114, "Ankle scales": 64,
}
for joint in root.children_recursive:
    if joint.type != "EMPTY":
        continue
    x, y, z = joint.matrix_world.translation
    name = joint.name
    if name.startswith("Drip"):
        name = "DripLeft" if x < 0 else "DripRight"
        assert joint.parent.name == "Jaw"
    pivots[name] = (-x, z, y)
    groups[name] = [obj for obj in joint.children if obj.type == "MESH"]
    for obj in groups[name]:
        # Narrow tank trim and badge bevels collapse at Sculpt's 1/4096 coordinate precision.
        if obj.name.startswith(("Hazard", "Trim")):
            obj.modifiers.clear()
        count = len(obj.evaluated_get(graph).data.loop_triangles)
        target = budgets.get(obj.name.split(".")[0], 68)
        obj.modifiers.new("Game mesh", "DECIMATE").ratio = min(1, target / count)

legs = {a + b for a in ("", "MidFront", "MidRear", "Rear") for b in ("Left", "Right")}
assert set(groups) == legs | {"Body", "Head", "Back", "Jaw", "DripLeft", "DripRight"}
assert bpy.data.objects["Jaw"].parent.name == "Head" and root["species"] == 35
bpy.context.view_layer.update()
export_atlas(assets.parent / "shared/Geometry/35.txt", "Behemoth", groups, pivots, 3.835 / 34.9, {})
