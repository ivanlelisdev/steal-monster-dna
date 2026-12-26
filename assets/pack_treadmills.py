"""Run with background bpy 4.3. Keep evaluated triangles, split at Roblox mesh limits."""
import base64
import json
from pathlib import Path

import bpy
import bmesh
import numpy as np
import zstandard

assert bpy.app.background
here = Path(__file__).resolve().parent
dest = here.parent / 'shared' / 'Geometry'


def read(items, field, width, dtype=np.float32):
    result = np.empty(len(items)*width, dtype)
    items.foreach_get(field, result)
    return result.reshape(-1, width)


def encode(data):
    return base64.b64encode(np.ascontiguousarray(data)).decode('ascii')


def prepare(scene):
    # Retessellate small rounded details only on the in-memory export copy.
    for obj in scene.objects:
        if not obj.parent:
            continue
        if obj.type == 'CURVE':
            obj.data.resolution_u = 4
            obj.data.bevel_resolution = 1
            continue
        for mod in obj.modifiers:
            if mod.type == 'BEVEL':
                mod.segments = 2 if mod.width >= .18 else 1
        name = obj.name.split('.')[0]
        if name not in ('Inset', 'Trim', 'Shaft'):
            continue
        bm = bmesh.new()
        if name == 'Inset':
            n = 16 if max(obj.scale) >= .85 else 10
            bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=n//2+1, radius=1)
        elif name == 'Trim':
            vs = obj.data.vertices
            for k in range(20):
                for j in (0,2,3,5,7,8):
                    bm.verts.new(vs[k*20+j].co)
            bm.verts.ensure_lookup_table()
            for k in range(0,120,6):
                for j in range(6):
                    a,b = k+j,k+(j+1)%6
                    bm.faces.new([bm.verts[v] for v in (a,(a+6)%120,(b+6)%120,b)])
        else:
            if len(obj.data.vertices) <= 24:
                bm.free()
                continue
            radius = max(v.co.xy.length for v in obj.data.vertices)
            depth = 2*max(v.co.z for v in obj.data.vertices)
            bmesh.ops.create_cone(bm,cap_ends=True,segments=16 if radius>.6 else 12,
                                  radius1=radius,radius2=radius,depth=depth)
        for face in bm.faces:
            face.smooth = True
        bm.to_mesh(obj.data)
        bm.free()
        obj.data.update()


def export(root, graph):
    groups = {}
    inverse = root.matrix_world.inverted()
    for obj in root.children:
        ev = obj.evaluated_get(graph)
        mesh = ev.to_mesh()
        mesh.calc_loop_triangles()
        mat, = mesh.materials
        tint = ''.join('%02x' % round(255*(1.055*c**(1/2.4)-.055)) for c in mat.diffuse_color[:3])
        glow = mat.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value
        kind = 'Glow' if glow >= .5 else 'Metal' if mat.name in ('Sun gold','Titanium','Gunmetal') else 'Shell'
        transform = np.array(inverse @ obj.matrix_world)
        xyz = read(mesh.vertices,'co',3) @ transform[:3,:3].T + transform[:3,3]
        if obj.name.startswith('Tread'):
            kind = 'Arrow'
        elif mat.name == 'Crystal edge' and obj.name.startswith('Inset'):
            # Blossom petals lose their shading under Roblox Neon.
            kind = 'Shell'
        corners = read(mesh.corner_normals,'vector',3) @ np.linalg.inv(transform[:3,:3])
        corners /= np.linalg.norm(corners,axis=1)[:,None]
        faces = read(mesh.loop_triangles,'vertices',3,np.int32)
        indices = read(mesh.loop_triangles,'loops',3,np.int32)
        data = groups.setdefault(kind, [])
        if kind != 'Arrow' or not data:
            data.append((xyz[faces], corners[indices], tint))
        ev.to_mesh_clear()
    assert 'Arrow' in groups
    parts = []
    for kind, pieces in groups.items():
        colors = sorted(set(p[2] for p in pieces))
        ids = np.concatenate([np.full(len(p),colors.index(c),np.uint8) for p,_,c in pieces])
        points, normals = [np.concatenate(cols)[:,:,[0,2,1]]*[1,1,-1] for cols in list(zip(*pieces))[:2]]
        for start in range(0,len(ids),19000):
            sl = slice(start,start+19000)
            pos = points[sl].reshape(-1,3)
            pivot = np.round((pos.max(0)+pos.min(0))/2,5)
            coords = np.rint((pos-pivot)*4096)
            assert np.abs(coords).max() < 32768
            vertices, inverse_ids = np.unique(coords.astype('<i2'),axis=0,return_inverse=True)
            assert np.max(np.abs(vertices[inverse_ids]/4096+pivot-pos)) < .000123
            faces = inverse_ids.reshape(-1,3)
            a,b,c = vertices.astype(np.int64)[faces].transpose(1,0,2)
            keep = np.any(np.cross(b-a,c-a),axis=1)
            packed = np.column_stack((faces.astype('<u2').view('u1'),ids[sl]))[keep]
            norm = np.rint(normals[sl][keep]*127).astype('i1')
            parts.append([kind,pivot.tolist(),colors,encode(vertices),encode(packed),encode(norm)])
    return parts


for page in range(1,4):
    bpy.ops.wm.open_mainfile(filepath=str(here/f'Treadmills{page}Detail.blend'))
    prepare(bpy.context.scene)
    graph = bpy.context.evaluated_depsgraph_get()
    for tier in range(page*8-7,page*8+1):
        root, = [o for o in bpy.data.objects if o.type=='EMPTY' and o.name.startswith(f'{tier:02} ')]
        parts = export(root,graph)
        data = encode(zstandard.compress(json.dumps(parts,separators=(',',':')).encode(),9))
        assert len(data) < 1000000
        (dest/f'Mill{tier}.txt').write_text(data,encoding='ascii')
        print(root.name,len(data),len(parts),flush=True)
