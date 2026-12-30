import bpy as b, json
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
E=D.parent/'exports';E.mkdir(exist_ok=True)
report={}
def stats(obs):
 dg=b.context.evaluated_depsgraph_get();vs=[];tri=0;mats=set();piv={};uv=[]
 for src in obs:
  o=src.evaluated_get(dg)
  piv[src.name]=[round(v,5) for v in o.matrix_world.translation]
  if o.type!='MESH':continue
  a=o.data;tri+=sum(len(f.vertices)-2 for f in a.polygons)
  vs.extend([o.matrix_world@v.co for v in a.vertices])
  mats.update(m.name for m in a.materials)
  if not a.uv_layers:uv.append(src.name)
  assert all(v.normal.length>.98 for v in a.vertices)
 return dict(bounds=[[round(fn(axis),5) for axis in zip(*vs)] for fn in (min,max)],triangles=tri,materials=sorted(mats),origins=piv,noUV=uv)
for n in ['Trails','Leaderboard','Hybrids','Fusion','Sell']:
 b.ops.wm.open_mainfile(filepath=str(D/'Plaza.blend'))
 root=b.data.objects[n];root.location.x=0
 b.ops.object.select_all(action='DESELECT')
 obs=[o for o in b.data.collections[n].all_objects if o.type in ('MESH','EMPTY')]
 for o in obs:o.select_set(True)
 b.context.view_layer.update()
 before=stats(obs)
 file=str(E/(n+'.glb'))
 b.ops.export_scene.gltf(filepath=file,export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.gltf(filepath=file,merge_vertices=False)
 after=stats(b.context.scene.objects)
 assert not after['noUV'] and before==after, (n,'roundtrip')
 assert all(o.data.uv_layers.active for o in b.context.scene.objects if o.type=='MESH')
 print(n,before['triangles'],after['triangles'],before['bounds'],after['bounds'])
 for k in before:
  if before[k]!=after[k]:print('DIFF',n,k,str(before[k])[:120],str(after[k])[:120])
 report[n]={k:v for k,v in after.items() if k!='origins'}
 report[n]['differences']=[k for k in before if before[k]!=after[k]]
(E/'checks.json').write_text(json.dumps(report,indent=2)+'\n')
