import bpy as b
from pathlib import Path
D=Path(__file__).resolve().parents[1]
b.ops.wm.open_mainfile(filepath=str(D/'source/NeonBat_Master.blend'))
s=b.context.scene
assert len([o for o in s.objects if o.type=='CAMERA'])==6
ims=[i for i in b.data.images if i.packed_file]
assert len(ims)==12,[(i.name,i.filepath) for i in ims]
dg=b.context.evaluated_depsgraph_get()
for n in ['Web 1','Web 2','Web 3','Canines','Fold','Pinna shell','Finger I','Finger II']:
 me=s.objects[n].evaluated_get(dg).data
 pts={tuple(round(c,5) for c in v.co) for v in me.vertices}
 from mathutils.kdtree import KDTree
 tree=KDTree(len(me.vertices))
 for v in me.vertices:tree.insert(v.co,v.index)
 tree.balance()
 error=max(tree.find((-v.co.x,v.co.y,v.co.z))[2] for v in me.vertices)
 print(n,error,flush=True)
 assert error<.0001
 assert me.uv_layers
print('Reopened',len(ims),'packed resources',len(s.objects),'objects',flush=True)
s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.samples=4;s.render.resolution_percentage=25
s.render.filepath=str(D/'qa/Reopened.png');b.ops.render.render(write_still=True)

