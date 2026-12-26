"""Export evaluated fence modules for shared/PackedMesh, one unit per stud."""
import base64
import json
import struct
from pathlib import Path

import bpy
import zstandard
from mathutils import Vector

assert bpy.app.background
here = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(here / 'HabitatFences.blend'))
graph = bpy.context.evaluated_depsgraph_get()


def encode(raw):
    return base64.b64encode(raw).decode('ascii')


def rgb(mat):
    return ''.join('%02x' % round(255 * (1.055 * c ** (1 / 2.4) - .055))
                   for c in mat.diffuse_color[:3])


def pack(module):
    groups = {}
    for obj in module.children:
        evaluated = obj.evaluated_get(graph)
        mesh = evaluated.to_mesh()
        mesh.calc_loop_triangles()
        transform = module.matrix_world.inverted() @ obj.matrix_world
        normal = transform.to_3x3().inverted().transposed()
        points = []
        for vertex in mesh.vertices:
            x, y, z = transform @ vertex.co
            points.append(tuple(round(v * 4096) for v in (x, z, -y)))
        for tri in mesh.loop_triangles:
            mat = mesh.materials[tri.material_index]
            strength = mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
            # Roblox Neon clips the pale facets and the blue sphere to solid light.
            key = 'Glow' if strength.default_value >= .5 and not obj.name.startswith('Quartz') else 'Shell'
            vertices, colors, faces, normals = groups.setdefault(key, ({}, [], bytearray(), bytearray()))
            tint = rgb(mat)
            if tint not in colors:
                colors.append(tint)
            a, b, c = [points[i] for i in tri.vertices]
            if not (Vector(b)-Vector(a)).cross(Vector(c)-Vector(a)).length_squared:
                continue
            indices = [vertices.setdefault(v, len(vertices)) for v in (a, b, c)]
            faces.extend(struct.pack('<HHHB', *indices, colors.index(tint)))
            for i in tri.loops:
                x, y, z = (normal @ mesh.corner_normals[i].vector).normalized()
                normals.extend(struct.pack('bbb', *(round(v * 127) for v in (x, z, -y))))
        evaluated.to_mesh_clear()
    for key, (vertices, colors, faces, normals) in groups.items():
        coords = b''.join(struct.pack('<hhh', *v) for v in vertices)
        assert 0 < len(faces) <= 20000 * 7 and len(normals) * 7 == len(faces) * 9
        yield [module.name.split()[0] + key, [0, 0, 0], colors, encode(coords), encode(faces), encode(normals)]


for slots in range(3, 9):
    group, = [o for o in bpy.data.objects if o.get('slots') == slots]
    assert group['pitch'] == 8
    parts = [part for name in ('Post', 'Span')
             for part in pack(bpy.data.objects[name + ' ' + group.name])]
    data = encode(zstandard.compress(json.dumps(parts, separators=(',', ':')).encode(), 12))
    assert len(data) < 1000000
    (here.parent / 'shared' / 'Geometry' / f'Fence{slots}.txt').write_text(data, encoding='ascii')
    print(group.name, len(data))
