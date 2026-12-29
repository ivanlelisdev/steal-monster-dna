import bpy as b,bmesh
from pathlib import Path
from mathutils.bvhtree import BVHTree
b.ops.wm.open_mainfile(filepath=str(Path(__file__).resolve().with_name('Skyfang.blend')))
s=b.context.scene;r=s.objects['Skyfang'];objects=list(r.children)
print(len(objects),len(r.data.bones))
for o in objects:
 assert o.data.uv_layers and all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in o.data.vertices)
 assert all(g.name in r.data.bones for g in o.vertex_groups)
for f in range(1,62):
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
 vs=[[],[],[]];trees={};paws={};tris=0
 for o in objects:
  ob=o.evaluated_get(dg);me=ob.data
  tris+=sum(len(p.vertices)-2 for p in me.polygons)
  for v in me.vertices:
   for i,c in enumerate(v.co):vs[i].append(c)
  trees[o.name]=BVHTree.FromObject(o,dg)
  if o.name.startswith('Digit'):
   n=o.vertex_groups[0].name;paws[n]=min(paws.get(n,10),min(v.co.z for v in me.vertices))
 seen={'Thorax'}
 while True:
  add={n for n in trees if n not in seen and any(trees[n].overlap(trees[k]) for k in seen)}
  if not add:break
  seen.update(add)
 assert not set(trees)-seen,(f,set(trees)-seen)
 if f in (1,25,36,61):print(f,tris,[round(max(v)-min(v),3) for v in vs],{n:round(z,4) for n,z in paws.items()},'isolated',set(trees)-seen,'jaw',round(r.pose.bones['Jaw'].rotation_axis_angle[0],3))
for f in range(1,62):
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
 for o in objects:
  if o.name.startswith('Digit'):
   z=min(v.co.z for v in o.evaluated_get(dg).data.vertices)
   assert z>-.0002 and (z<.0002 or o.vertex_groups.get('FrontPaw.R')), (f,z)
print('61 frames checked')


