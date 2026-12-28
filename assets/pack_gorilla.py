"""Export both gorilla sculpts with matching rest and chase mouth vertex indices."""
import json
import sys
from pathlib import Path
import struct
import bpy
from mathutils import Matrix
from pack_sculpt import encode
from pack_atlas import export_atlas

if not bpy.app.background:
    raise RuntimeError("Run in a separate background process")

assets = Path(__file__).resolve().parent


def export(species):
    source, root_name, prefix = {
        31: ("GiantGorillaHero.blend", "GiantGorilla", "Gorilla"),
        36: ("VenomKong.blend", "VenomKong", "Venom"),
    }[species]
    path = assets.parent / f"shared/Geometry/{species}.txt"
    bpy.ops.wm.open_mainfile(filepath=str(assets / source))
    scene = bpy.context.scene
    scene.frame_set(1)
    root = bpy.data.objects[root_name]
    groups, pivots = {}, {}
    for joint in root.children_recursive:
        if joint.type != "EMPTY" or joint.name.startswith(("Pauldron", "Gauntlet", "Jaw")):
            continue
        x, y, z = joint.matrix_world.translation
        pivots[joint.name] = (-x, z, y)
        groups[joint.name] = [obj for obj in joint.children if obj.type == "MESH"]
        if joint.name.startswith("Arm"):
            for child in joint.children:
                if child.type == "EMPTY":
                    groups[joint.name].extend(child.children)
    expected = {"Body", "Back", "Head", "ArmLeft", "ArmRight", "RearLeft", "RearRight"}
    if species == 36:
        expected.add("Tail")
    assert set(groups) == expected
    flex = [o for o in groups["Head"] if o.data.shape_keys]
    groups["Head"] = [o for o in groups["Head"] if o not in flex]
    groups["Mouth"] = flex + list(bpy.data.objects["Jaw"].children)
    pivots["Mouth"] = pivots["Head"]
    assert len(flex) == 5
    assert sum(map(len, groups.values())) == (192 if species == 36 else 156)
    assert {obj for group in groups.values() for obj in group} == {obj for obj in root.children_recursive if obj.type == "MESH"}
    if species == 36:
        assert len(groups["Tail"]) == 10

    graph = bpy.context.evaluated_depsgraph_get()
    # Replace the missing bevel's lip coverage at rest without moving the open fangs.
    seal = bpy.data.objects["Muzzle rim"].data.shape_keys.key_blocks["Lip seal"]
    for i, point in enumerate(seal.data):
        if 48 <= i < 96 and i % 24 > 12:
            point.co.y -= .115
            if i >= 72:
                point.co.z += .012

    budgets = {
        "Barrel": 260, "Skull": 380, "Trapezius": 260, "Haunch": 180, "Thigh": 180,
        "Bicep": 210, "Deltoid": 180, "Forearm": 170, "Elbow": 140, "Instep": 140,
        "Bracer shell": 360, "Pauldron vault": 420, "Rolled lip": 160, "Forged edge": 130,
        "Inner guard": 160, "Wrist liner": 120, "Leaf blade": 144, "Citrus stud": 70,
        "Palm": 160, "Knuckle": 106, "Tongue root": 140, "Fang": 52, "Brow": 70,
        "Folded digit": 260, "Opposed thumb": 190, "Leaf mantle": 120, "Midrib": 42,
        "Tail spine": 320, "Solar band": 340, "Venom barb": 320, "Counter hook": 170,
        "Nostril": 40, "Catchlight": 32, "Nose": 140, "Mask": 150,
    }
    for objects in groups.values():
        for obj in objects:
            if obj in flex:
                # A bevel or decimation can change vertex order when the lips close.
                for mod in list(obj.modifiers):
                    if mod.type != "SUBSURF" or obj.name != "Muzzle rim":
                        obj.modifiers.remove(mod)
                continue
            count = len(obj.evaluated_get(graph).data.loop_triangles)
            target = budgets.get(obj.name.split(".")[0], 90)
            if count > target:
                obj.modifiers.new("Game mesh", "DECIMATE").ratio = target / count

    bpy.context.view_layer.update()
    points = [o.matrix_world @ v.co for objects in groups.values() for o in objects
              for v in o.evaluated_get(graph).data.vertices]
    floor = min(v.z for v in points)
    scale = 3.823 / (max(v.z for v in points) - floor)
    offsets = dict.fromkeys(groups, -floor * scale)
    for name in ("RearLeft", "RearRight"):
        sole = min((obj.matrix_world @ v.co).z for obj in groups[name]
                   for v in obj.evaluated_get(graph).data.vertices)
        offsets[name] = -sole * scale

    def mouth_points(frame):
        scene.frame_set(frame)
        data = bytearray()
        for obj in sorted(groups["Mouth"], key=lambda obj: obj.name):
            matrix = Matrix.Scale(scale, 4) @ obj.matrix_world
            for vertex in obj.evaluated_get(graph).data.vertices:
                x, y, z = matrix @ vertex.co
                data.extend(struct.pack("<hhh", *(round(v * 4096) for v in (-x, z+offsets['Mouth'], y))))
        return encode(data)

    opened = mouth_points(20)
    closed = mouth_points(1)
    assert len(opened) == len(closed) and opened != closed
    export_atlas(path, prefix, groups, pivots, scale, offsets)
    parts = json.loads(path.read_text())
    mouth = parts[-1]
    assert mouth[0] == "Mouth" and mouth[3] == closed
    mouth.append(opened)
    payload = json.dumps(parts, separators=(",", ":"))
    assert len(payload) < 900_000
    path.write_text(payload, encoding="ascii")


if __name__ == "__main__":
    export(int(sys.argv[1]) if len(sys.argv) > 1 else 31)
