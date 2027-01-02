"""Build an isolated Pet7 candidate with Blender 4.3 in background mode."""
from pathlib import Path
import bpy as b
import json
from PIL import Image
from mathutils import Vector

assert b.app.background
src = Path(__file__).resolve().parent
out = src.parents[1] / 'StaticExports' / 'DunePup'
out.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(src/'DunePup.blend'))
b.context.scene.frame_set(1)
rig = b.data.objects['DunePup']
shell = b.data.objects['DunePup.Coat']
mesh = shell.evaluated_get(b.context.evaluated_depsgraph_get()).data
mesh.calc_loop_triangles()
scale = 3.781 / max(v.co.z for v in mesh.vertices)
groups = {'Body':['Body','Spine','Neck'], 'Head':['Head','Eye.L','Eye.R'],
          'Tail':['Tail','Plume'], 'Jaw':['Jaw']}
for side, suffix in [('Left','.R'),('Right','.L')]:
    groups['Ear'+side]=['Ear'+suffix]
    for key, joint in [('', 'Fore'), ('Rear','Rear')]:
        groups[key+side]=[joint+s+suffix for s in ('','Shin','Paw')]
owner = {bone:key for key,bones in groups.items() for bone in bones}
# Keep the flexible mouth lining intact on the head side of the jaw hinge.
labels = []
for v in mesh.vertices:
    keys={owner[shell.vertex_groups[g.group].name] for g in v.groups}
    if len(keys)>1:
        assert keys=={'Head','Jaw'}
    labels.append('Head' if 'Head' in keys else keys.pop())
while True:
    changed=False
    for edge in mesh.edges:
        i,j=edge.vertices
        if labels[i]!=labels[j]:
            assert {labels[i],labels[j]}=={'Head','Jaw'}
            labels[i]=labels[j]='Head'
            changed=True
    if not changed: break
triangles = {key:[] for key in groups}
for tri in mesh.loop_triangles:
    key, = {labels[i] for i in tri.vertices}
    triangles[key].append(tri)
assert sum(map(len, triangles.values())) == 14044
def game(p):
    return Vector((-p.x,p.z,p.y))*scale
manifest = {}
b.ops.object.select_all(action='DESELECT')
for index,(key,tris) in enumerate(triangles.items(),1):
    name = f'Pet7_{index:02}'
    assert tris and len(tris)<20000
    ids = sorted({i for t in tris for i in t.vertices})
    remap = {i:j for j,i in enumerate(ids)}
    pts = [game(mesh.vertices[i].co) for i in ids]
    lo,hi = [Vector([fn(axis) for axis in zip(*pts)]) for fn in (min,max)]
    center = (lo+hi)*.5
    pivot = game(rig.data.bones[groups[key][0]].head_local)
    manifest[name] = [key,list(center),list(hi-lo),list(pivot),'DunePup',len(tris)]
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
assert len(manifest)==10
target = out/'Pet7.glb'
b.ops.export_scene.gltf(filepath=str(target),use_selection=True,export_materials='NONE',
                       export_animations=False,export_yup=True)
(out/'parts.json').write_text(json.dumps(manifest,indent=2))
Image.open(src/'export/BaseColor.png').resize((1024,1024),Image.Resampling.LANCZOS).save(out/'DunePup.png')
Image.open(src/'qa/Hero.png').resize((192,192),Image.Resampling.LANCZOS).save(out/'Pet7.png')
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(target))
assert {o.name for o in b.context.scene.objects} == set(manifest)
for obj in b.context.scene.objects:
    _,_,size,_,_,count = manifest[obj.name]
    assert obj.data.uv_layers.active and len(obj.data.polygons)==count
    assert (obj.dimensions.xzy-Vector(size)*.28).length<.001
