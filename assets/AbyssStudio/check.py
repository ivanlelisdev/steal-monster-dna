import bpy as b,bmesh
from mathutils.bvhtree import BVHTree
from pathlib import Path
b.ops.wm.open_mainfile(filepath=str(Path(__file__).resolve().with_name('AbyssDrake.blend')))
s=b.context.scene;r=s.objects['AbyssDrake'];objects=list(r.children)
print(len(objects),len(r.data.bones))
for o in objects:
 assert o.data.uv_layers and all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in o.data.vertices),o.name
 assert all(g.name in r.data.bones for g in o.vertex_groups)
 assert tuple(o.scale)==(1,1,1)
for f in range(1,122):
 s.frame_set(f);dg=b.context.evaluated_depsgraph_get()
 vs=[[],[],[]];trees={};tris=0
 for o in objects:
  me=o.evaluated_get(dg).data
  tris+=len(me.loop_triangles)
  for v in me.vertices:
   for i,c in enumerate(v.co):vs[i].append(c)
  trees[o.name]=BVHTree.FromObject(o,dg)
 seen={'Mantle'}
 while True:
  add={n for n in trees if n not in seen and any(trees[n].overlap(trees[k]) for k in seen)}
  if not add:break
  seen.update(add)
 assert not set(trees)-seen,(f,set(trees)-seen)
 assert min(vs[2])>-.0002,(f,min(vs[2]))
 if f in (1,25,61,121):print(f,tris,[round(max(v)-min(v),3) for v in vs],round(min(vs[2]),3),set(trees)-seen,round(r.pose.bones['Jaw'].rotation_axis_angle[0],3))




