import bpy as b,math
from mathutils import Vector as V,Quaternion
b.ops.wm.open_mainfile(filepath='Bramblehorn.blend')
s=b.context.scene;r=s.objects['Bramblehorn'];s.frame_set(85)
for n,deg in [('Neck',34),('Head',59)]:
 p=r.pose.bones[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V((0,0,1)),math.radians(deg));p.keyframe_insert('rotation_quaternion',frame=85)
for n,deg in [('UpperFront.R',-75),('LowerFront.R',110),('FootFront.R',-8),('UpperRear.L',0),('LowerRear.L',0),('FootRear.L',0)]:
 p=r.pose.bones[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V((0,1,0)),math.radians(deg));p.keyframe_insert('rotation_quaternion',frame=85)
cam=s.camera;cam.location=V((20,23,2))*.274+V((.95,.27,2.32))*.274;cam.rotation_euler=V((-20,-23,-2)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=7.05*.274
s.render.resolution_x=1120;s.render.resolution_y=840;s.cycles.samples=7;s.render.filepath=b.path.abspath('//Turn.png');s.frame_set(85)
s.render.filepath=b.path.abspath('//Turn.png')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=b.path.abspath('//Lookback.blend'))
b.ops.render.render(write_still=True)
