import bpy as b,math
from mathutils import Vector as V,Quaternion
b.ops.wm.open_mainfile(filepath='Bramblehorn.blend')
s=b.context.scene;r=s.objects['Bramblehorn'];s.frame_set(85)
for n,deg in [('Neck',52),('Head',45)]:
 p=r.pose.bones[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V((0,0,1)),math.radians(deg));p.keyframe_insert('rotation_quaternion',frame=85)
for n,deg in [('UpperFront.R',-83),('LowerFront.R',117),('FootFront.R',28),('UpperRear.L',0),('LowerRear.L',0),('FootRear.L',0)]:
 p=r.pose.bones[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V((0,1,0)),math.radians(deg));p.keyframe_insert('rotation_quaternion',frame=85)
p=r.pose.bones['Head']
p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V((0,1,0)),-.04)@p.rotation_quaternion
p.keyframe_insert('rotation_quaternion',frame=85)
def shift(n,v):
 p=r.pose.bones[n];p.location=p.bone.matrix_local.to_3x3().inverted()@V(v)*.274;p.keyframe_insert('location',frame=85)
shift('Neck',(-.195,.32,.023))
shift('UpperFront.R',(.266,-.173,-.252))
for n,deg in [('UpperRear.R',-36),('LowerRear.R',-24),('FootRear.R',60)]:
 p=r.pose.bones[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V((0,1,0)),math.radians(deg));p.keyframe_insert('rotation_quaternion',frame=85)
s.frame_set(85)
z=min((o.evaluated_get(b.context.evaluated_depsgraph_get()).data.vertices[i].co.z) for o in r.children if o.vertex_groups[0].name=='FootRear.R' for i in range(len(o.data.vertices)))
shift('UpperRear.R',(0,0,-z/.274))
cam=s.camera;cam.location=V((16,24,2))*.274+V((.52,.26,2.311))*.274;cam.rotation_euler=V((-16,-24,-2)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=6.998*.274
s.render.resolution_x=1120;s.render.resolution_y=840;s.cycles.samples=7;s.render.filepath=b.path.abspath('//Turn.png');s.frame_set(85)
s.render.filepath=b.path.abspath('//Turn.png')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=b.path.abspath('//Lookback.blend'))

cam.location+=cam.rotation_euler.to_matrix()@V((.611,0.456,0))*.274
cam.data.ortho_scale=1.8*.274
s.render.resolution_x=504;s.render.resolution_y=342;s.cycles.samples=3
s.render.filepath=b.path.abspath('//Check.png')
b.ops.render.render(write_still=True)

