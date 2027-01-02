"""Verify sampled joint motion from the saved scene against the GLB."""
from pathlib import Path
import bpy
assert bpy.app.background
root=Path(__file__).resolve().parent
def samples():
    scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    result=[]
    for frame in range(1,85):
        scene.frame_set(frame)
        jaw=arm.pose.bones['Jaw']
        result.append(jaw.matrix_basis.to_quaternion().angle)
    return result
bpy.ops.wm.open_mainfile(filepath=str(root/'DunePup.blend'))
angles=samples()
assert abs(angles[11]-.46)<.001 and max(angles[0],angles[-1])<.001
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root/'export/DunePup.glb'))
imported=samples()
print('Peak',max(imported),'at',imported.index(max(imported))+1)
assert max(abs(x-y) for x,y in zip(angles,imported))<.002
print('Jaw motion matches over 84 frames')
