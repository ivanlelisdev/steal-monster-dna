import bpy as b
from pathlib import Path
from mathutils.bvhtree import BVHTree
b.ops.wm.open_mainfile(filepath=str(Path('Frostbite.blend').resolve()))
s=b.context.scene;r=s.objects['Frostbite'];g=b.context.evaluated_depsgraph_get()
assert r['Jaw Open']==0 and len(r.data.bones)==28
parts=list(r.children)
def tree(o):return BVHTree.FromObject(o,g)
ts={o.name:tree(o) for o in parts}
seen={'Torso'}
for i in range(12):seen.update(k for k in ts if k not in seen and any(ts[k].overlap(ts[j]) for j in seen))
print('isolated',set(ts)-seen,flush=True)
feet=[o for o in parts if o.name.startswith(('Paw','Toe','Claw'))]
faults=set();low=[]
for f in range(1,122):
 s.frame_set(f)
 low.append(min(v.co.z for o in feet for v in o.evaluated_get(g).data.vertices))
 for tooth in [s.objects['Saber'],s.objects['Saber.001']]:
  t=tree(tooth)
  for o in feet+[s.objects['Chin'],s.objects['Gums'],s.objects['Tongue']]:
   if t.overlap(tree(o)):faults.add((f,o.name))
print('contact',min(low),max(low),'intersections',sorted(faults)[:12],flush=True)
assert not faults and max(map(abs,low))<.0001
