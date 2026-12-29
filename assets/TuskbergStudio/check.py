import bpy as b
from mathutils.bvhtree import BVHTree
from pathlib import Path
b.ops.wm.open_mainfile(filepath=str(Path('Tuskberg.blend').resolve()))
s=b.context.scene;r=s.objects['Tuskberg']
d=b.context.evaluated_depsgraph_get()
assert r['Jaw Open']==0 and len(r.data.bones)==24
bad=[];ground=[]
for f in range(1,122):
 s.frame_set(f)
 def tree(n):return BVHTree.FromObject(s.objects[n],d)
 t=tree('Ringed trunk')
 if any(t.overlap(tree('Crescent.'+side)) for side in 'LR'):bad.append(f)
 ground.append(min(v.co.z for v in s.objects['Ringed trunk'].evaluated_get(d).data.vertices))
 if f in (1,85,109):print(f, [round(min(v.co.z for v in o.evaluated_get(d).data.vertices),4) for o in r.children if o.name.startswith('Snowshoe')])
print('trunk collisions',bad,'ground clearance',min(ground))
