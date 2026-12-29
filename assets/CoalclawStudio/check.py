from pathlib import Path
import bpy as b
from mathutils.bvhtree import BVHTree
b.ops.wm.open_mainfile(filepath=str(Path('Coalclaw.blend').resolve()))
s=b.context.scene;r=s.objects['Coalclaw'];g=b.context.evaluated_depsgraph_get()
feet=[o for o in r.children if o.name.startswith('Tarsus')]
print(len(r.data.bones),len(feet))
assert len(feet)==8 and len(r.data.bones)==34
bad=set();height=[]
for i in range(1,122):
 s.frame_set(i)
 z=[min(v.co.z for v in o.evaluated_get(g).data.vertices) for o in feet]
 height.append(min(z))
 if i in [1,85]:print(i,z)
 assert sum(h<.004 for h in z)>=4
 for suffix in ('','.001'):
  def tree(n):return BVHTree.FromObject(s.objects[n+suffix],g)
  for n in ['Tooth','Dactyl']:
   for k in ['Hook','Molten edge']:
    if tree(n).overlap(tree(k)):bad.add((n,k,i))
print('contacts',min(height),max(height),'claw hits',len(bad),sorted(bad)[:4])
assert max(map(abs,height))<.003 and not bad
