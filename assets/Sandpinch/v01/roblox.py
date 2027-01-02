"""Build an isolated Pet8 candidate with Blender 4.3 in background mode."""
from pathlib import Path
import bpy as b
import json
from PIL import Image
from mathutils import Vector

assert b.app.background
src = Path(__file__).resolve().parent
out = src.parents[1] / 'StaticExports' / 'Sandpinch'
out.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(src/'Sandpinch.blend'))
b.context.scene.frame_set(1)
rig = b.data.objects['Sandpinch']
shell = b.data.objects['Sandpinch.Shell']
mesh = shell.evaluated_get(b.context.evaluated_depsgraph_get()).data
mesh.calc_loop_triangles()
scale = 4.26 / max(v.co.z for v in mesh.vertices)
groups = {'Body':['Body','Spine'], 'Head':['Head','Brow','Eye.L','Eye.R'],
          'Tail':[bone.name for bone in rig.data.bones if bone.name.startswith('Tail')]+['Sting']}
for side, suffix in [('Left','.R'),('Right','.L')]:
    for i, prefix in enumerate(['','Arm','Rear']):
        groups[prefix+side] = [f'{joint}{i}{suffix}' for joint in ('Hip','Knee','Foot')]
    groups['Claw'+side] = [joint+suffix for joint in ('Arm','Elbow','Palm')]
    groups['Pincer'+side] = ['Pincer'+suffix]
owner = {bone:key for key,bones in groups.items() for bone in bones}
labels = [owner[shell.vertex_groups[v.groups[0].group].name] for v in mesh.vertices]
triangles = {key:[] for key in groups}
for tri in mesh.loop_triangles:
    key, = {labels[i] for i in tri.vertices}
    triangles[key].append(tri)
assert sum(map(len, triangles.values())) == 14396
def game(p):
    return Vector((-p.x,p.z,p.y))*scale
manifest = {}
b.ops.object.select_all(action='DESELECT')
for index,(key,tris) in enumerate(triangles.items(),1):
    name = f'Pet8_{index:02}'
    assert tris and len(tris)<20000
    ids = sorted({i for t in tris for i in t.vertices})
    remap = {i:j for j,i in enumerate(ids)}
    pts = [game(mesh.vertices[i].co) for i in ids]
    lo,hi = [Vector([fn(axis) for axis in zip(*pts)]) for fn in (min,max)]
    center = (lo+hi)*.5
    pivot = game(rig.data.bones[groups[key][0]].head_local)
    manifest[name] = [key,list(center),list(hi-lo),list(pivot),'Sandpinch',len(tris)]
    data = b.data.meshes.new(name)
    data.from_pydata([(p.x*.28,-p.z*.28,p.y*.28) for p in (pt-center for pt in pts)],
                     [],[[remap[i] for i in t.vertices] for t in tris])
    uv = data.uv_layers.new()
    normals = []
    for j,i in enumerate(i for t in tris for i in t.loops):
        uv.data[j].uv = mesh.uv_layers.active.data[i].uv
        n = mesh.corner_normals[i].vector
        normals.append((-n.x,-n.y,n.z))
    data.normals_split_custom_set(normals)
    obj = b.data.objects.new(name,data)
    b.context.scene.collection.objects.link(obj)
    obj.select_set(True)
assert len(manifest)==13
target = out/'Pet8.glb'
b.ops.export_scene.gltf(filepath=str(target),use_selection=True,export_materials='NONE',
                       export_animations=False,export_yup=True)
(out/'parts.json').write_text(json.dumps(manifest,indent=2))
Image.open(src/'export/BaseColor.png').resize((1024,1024),Image.Resampling.LANCZOS).save(out/'Sandpinch.png')
Image.open(src/'qa/Hero.png').resize((192,192),Image.Resampling.LANCZOS).save(out/'Pet8.png')
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(target))
assert {o.name for o in b.context.scene.objects} == set(manifest)
for obj in b.context.scene.objects:
    _,_,size,_,_,count = manifest[obj.name]
    assert obj.data.uv_layers.active and len(obj.data.polygons)==count
    assert (obj.dimensions.xzy-Vector(size)*.28).length<.001
