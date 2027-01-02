"""Compare the bound vertices and driver motion after GLB round trip."""
import bpy as b
from pathlib import Path
import numpy as np
assert b.app.background
D=Path(__file__).resolve().parent
def sample():
    S=b.context.scene
    arm=next(o for o in S.objects if o.type=='ARMATURE')
    mesh=next(o for o in S.objects if o.type=='MESH')
    bounds=[]
    jaw=[]
    for f in range(1,82):
        S.frame_set(f)
        jaw.append(arm.pose.bones['Jaw'].matrix_basis.to_quaternion().angle)
        o=mesh.evaluated_get(b.context.evaluated_depsgraph_get())
        xyz=np.empty(len(o.data.vertices)*3,dtype='f')
        o.data.vertices.foreach_get("co",xyz)
        xyz=xyz.reshape(-1,3)
        bounds.append([xyz.min(0),xyz.max(0)])
    return np.array(jaw),np.array(bounds)
b.ops.wm.open_mainfile(filepath=str(D/'Cactuskip.blend'))
a,x=sample()
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(D/'export/Cactuskip.glb'))
c,y=sample()
print('Jaw and bounds deltas',max(abs(a-c)),abs(x-y).max(),'ground',y[:,0,2].min())
assert abs(c[11]-.29)<.001 and c[0]<.001 and max(abs(a-c))<.002
assert abs(x-y).max()<.002 and y[:,0,2].min()>-.002
