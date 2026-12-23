"""Bake the approved pose, face palette and split normals into the Sculpt format."""
import base64
import json
import struct
from pathlib import Path
import bpy

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "Spriglet.blend"))
graph = bpy.context.evaluated_depsgraph_get()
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


def encode(data):
    return base64.b64encode(data).decode("ascii")


parts = []
for group, objects in groups.items():
    # Both hoof soles sit .867 below the joint when rotated into stance.
    px, py, pz = pivots[group]
    ground = .867 - py if group.endswith(("Left", "Right")) else 0
    points, faces, normals = bytearray(), bytearray(), bytearray()
    palette = []
    for obj in sorted(objects, key=lambda o: o.name):
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.data
        mesh.calc_loop_triangles()
        matrix = evaluated.matrix_world
        normal_matrix = matrix.to_3x3().inverted().transposed()
        offset = len(points) // 6
        for vertex in mesh.vertices:
            x, y, z = matrix @ vertex.co
            points.extend(struct.pack("<hhh", round(-x*4096), round((z+ground)*4096), round(y*4096)))
        corners = mesh.corner_normals
        for tri in mesh.loop_triangles:
            color = mesh.materials[tri.material_index].name
            if color not in palette:
                palette.append(color)
            faces.extend(struct.pack("<HHHB", *(offset+i for i in tri.vertices), palette.index(color)))
            for loop in tri.loops:
                x, y, z = (normal_matrix @ corners[loop].vector).normalized()
                normals.extend(struct.pack("bbb", round(-x*127), round(z*127), round(y*127)))
    assert 0 < len(faces)//7 <= 20000 and len(points)//6 <= 60000
    assert len(normals)*7 == len(faces)*9
    parts.append([group, (px, py+ground, pz), palette, encode(points), encode(faces), encode(normals)])
    print(group, len(faces)//7)
assert sum(len(g) for g in groups.values()) == 80
(assets.parent / "shared/Geometry/1.txt").write_text(json.dumps(parts, separators=(",", ":")), encoding="ascii")
