"""Bake the closed Abyss Drake and its independent throat and venom pivots."""
from pathlib import Path
from math import pi
import bpy
import bmesh
from pack_atlas import export_atlas

if not bpy.app.background:
    raise RuntimeError("Run in a separate background process")

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "AbyssDrake.blend"))
root = bpy.data.objects["Abyss Drake"]
assert root["species"] == 37
# Authored with the snout pointing +X. Sculpt expects a -Y facing creature.
root.rotation_euler.z = -pi / 2
bpy.context.scene.frame_set(1)
groups, pivots = {}, {}
graph = bpy.context.evaluated_depsgraph_get()
budgets = {
    "Orbital crown": 5100, "Blade tooth": 87, "Orbit": 199, "Iris": 158,
    "Pupil": 134, "Glint": 60, "Throat": 152, "Venom": 221, "Tongue": 195,
    "Lower gum": 175, "Jaw hinge": 182, "Mandible": 354, "Photophore": 48,
    "Trunk": 335, "Belly": 281, "Upper limb": 229, "Talon": 136, "Claw": 80,
    "Caudal keel": 424, "Caudal stripe": 308, "Tail scute": 187,
}
for joint in root.children_recursive:
    if joint.type != "EMPTY" and joint.name not in ("Throat", "Venom"):
        continue
    x, y, z = joint.matrix_world.translation
    pivots[joint.name] = (-x, z, y)
    groups[joint.name] = [joint] if joint.type == "MESH" else [
        o for o in joint.children if o.type == "MESH" and o.name not in ("Throat", "Venom")]
    for obj in groups[joint.name]:
        if obj.modifiers.get("Membrane"):
            # The nine coincident tip vertices otherwise bevel to zero-area faces.
            obj.modifiers.remove(obj.modifiers["Rounded margin"])
            bm = bmesh.new()
            bm.from_mesh(obj.data)
            bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.0001)
            bm.to_mesh(obj.data)
            bm.free()
        for mod in obj.modifiers:
            if mod.type == "SUBSURF":
                mod.levels = 1

assert set(groups) == {"ArmLeft", "ArmRight", "RearLeft", "RearRight", "Head", "Throat",
                       "Jaw", "Venom", "Body", "Back", "Tail"}
assert {o for objs in groups.values() for o in objs} == {o for o in root.children_recursive if o.type == "MESH"}
bpy.context.view_layer.update()
for objs in groups.values():
    for obj in objs:
        name = obj.name.split(".")[0]
        target = budgets.get(name, 157)
        if name.endswith("vein") or name.endswith("trailing edge"):
            target = 63
        elif name.endswith("leading edge"):
            target = 145
        count = len(obj.evaluated_get(graph).data.loop_triangles)
        if count > target:
            mod = obj.modifiers.new("Game mesh", "DECIMATE")
            mod.ratio = target / count
            if name == "Orbital crown":
                bm = bmesh.new()
                bm.from_mesh(obj.data)
                border = {v.index for e in bm.edges if not e.is_contiguous or
                          e.link_faces[0].material_index != e.link_faces[1].material_index for v in e.verts}
                bm.free()
                mask = obj.vertex_groups.new(name="Simplify interior")
                mask.add(list(set(range(len(obj.data.vertices))) - border), 1, "REPLACE")
                mod.vertex_group = mask.name
                mod.vertex_group_factor = 30

bpy.context.view_layer.update()
def heights(objs):
    return ((o.matrix_world @ v.co).z for o in objs for v in o.evaluated_get(graph).data.vertices)

height = max(max(heights(objs)) for objs in groups.values())
scale = 3.823 / height
offsets = {name: -scale * min(heights(groups[name])) for name in ("ArmLeft", "ArmRight", "RearLeft", "RearRight")}
print("Height", height, "Scale", scale, "Ground", offsets, flush=True)
export_atlas(assets.parent / "shared/Geometry/37.txt", "Abyss", groups, pivots, scale, offsets)
