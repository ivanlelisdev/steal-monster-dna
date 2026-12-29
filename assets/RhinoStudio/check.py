from pathlib import Path
import bpy as b
from mathutils.bvhtree import BVHTree
b.ops.wm.open_mainfile(filepath=str(Path("ScrapRhino.blend").resolve()))
s=b.context.scene;r=s.objects['ScrapRhino'];g=b.context.evaluated_depsgraph_get()
assert len(r.data.bones)==20 and r['Jaw Open']==0
feet=[o for o in r.children if o.name.startswith(('Tread','Sabatons'))]
bounds=[];bad=[]
for i in range(1,122):
 s.frame_set(i)
 z=[min(v.co.z for v in o.evaluated_get(g).data.vertices) for o in feet]
 if i in (1,25,85,109):print(i,z)
 bounds.append(min(z))
 def t(n):return BVHTree.FromObject(s.objects[n],g)
 if t('Upper muzzle').overlap(t('Lower jaw')):bad.append(i)
print('ground',min(bounds),max(bounds),'jaw collisions',bad)
assert not bad and max(map(abs,bounds))<.0001
