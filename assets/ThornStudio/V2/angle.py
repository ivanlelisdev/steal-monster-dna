exec(open('half.py').read().split("r=sc.objects")[0].replace('Thornclaw.blend','Showcase.blend'))
r=sc.objects['Thornclaw']
p=r.pose.bones['Head']
p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V((0,0,1)),math.radians(54))
p.keyframe_insert('rotation_quaternion',frame=25)
render('Trial',25,(16,24,2),8.16,(.153,0,2.49))
b.ops.wm.save_as_mainfile(filepath=str(out/'Turn.blend'))
