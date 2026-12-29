import bpy as b
from mathutils.bvhtree import BVHTree
from pathlib import Path
b.ops.wm.open_mainfile(filepath=str(Path('Cryorex.blend').resolve()))
s=b.context.scene;r=s.objects['Cryorex'];dg=b.context.evaluated_depsgraph_get()
for f in [1,34,71]:
 s.frame_set(f)
 m={o:BVHTree.FromObject(o,dg) for o in r.children}
 for o in m:
  a=[q.name for q in m if q!=o and m[q].overlap(m[o])]
  if (not a and f==1) or o.name=='Saber':print(f,o.name,tuple(round(v/.321,2) for v in o.data.vertices[0].co),a)
