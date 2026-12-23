"""Bake the approved pose, face palette and split normals into the Sculpt format."""
import base64
import json
import struct
from mathutils import Matrix
import bpy


def encode(data):
    return base64.b64encode(data).decode("ascii")


def bake(path, groups, pivots, scale, offsets):
    graph = bpy.context.evaluated_depsgraph_get()
    parts = []
    for group, objects in groups.items():
        px, py, pz = pivots[group]
        ground = offsets.get(group, 0)
        points, faces, normals = bytearray(), bytearray(), bytearray()
        palette = []
        for obj in sorted(objects, key=lambda o: o.name):
            evaluated = obj.evaluated_get(graph)
            mesh = evaluated.data
            mesh.calc_loop_triangles()
            matrix = Matrix.Scale(scale, 4) @ evaluated.matrix_world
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
        parts.append([group, (px*scale, py*scale+ground, pz*scale), palette, encode(points), encode(faces), encode(normals)])
        print(group, len(faces)//7)
    path.write_text(json.dumps(parts, separators=(",", ":")), encoding="ascii")
