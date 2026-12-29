exec(open('views.py').read().split("exec(src[src.index('for name")[0])
sc.frame_set(34)
for side in ('.L','.R'):
 w=pb['Wing'+side];w.rotation_quaternion=Quaternion((1,0,0,0));w.keyframe_insert('rotation_quaternion',frame=34)
sc.view_settings.exposure-=.27
for n,pos,width,tr in [('Front',(25,0,1),8.19,(0,0,2.51)),('Rear',(-25,0,1),8.19,(0,0,2.51)),('Top',(0,0,25),9.45,(0,0,2.51)),('QuarterRear',(-16,-25,4),8.63,(-.49,0,2.54)),('Side',(0,-25,1),7.85,(-.1,0,2.49))]:
 render(n,34,pos,width,tr,(592,444))
