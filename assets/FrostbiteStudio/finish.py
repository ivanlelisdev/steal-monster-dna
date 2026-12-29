from pathlib import Path
p=Path('frost.py');t=p.read_text().replace('-v*1.6 if rear else -23','-v*1.6 if rear else 23').replace('pt(-.47,4.55,3.47)','pt(-.67,5.37,3.46)').replace('pt(-1.26,3.57,2.26)','pt(-1.64,4.02,2.25)').replace('pt(-.96,2.15,2.56)','pt(-1.26,2.36,2.56)').replace('pt(-.37,.51,.51)','pt(-.27,.26,.51)').replace('(.45-j*.15','(.16-j*.14').replace("tuft('Blade',snow", """tuft('Ice mantle',snow,head,(1.63,.693*s,2.813),(.27,s*.835,2.344),.287,.183,(0,s,0))
 tuft('Ice mantle lower',snow,head,(1.69,.66*s,2.699),(.667,s*.895,2.024),.235,.157,(0,s,0))
 tuft('Blade',snow""").replace('Toe\',snow if not rear else fur',"Toe',snow").replace('band(meshes[-1],gem,[1],12)','band(meshes[-1],sky,[2],12)').replace('(.491,1.018*s','(.415,1.018*s').replace('Brow\',snow',"Brow',snow").replace('2.21)+off','2.21)+off').replace('(.29,.32)','(.25,.32)').replace('(.977,0,2.21','(.977,0,2.21').replace('(.12,','(.12,')
t=t.replace('heights=[]',"""for f in [1,12,34,42,51,61,71,81,91,101,111,121]:
 sc.frame_set(f)
 for side in ['.L','.R']:
  for tag in ['Front','Rear']:
   n=tag+side
   upper=pb['Upper'+n]
   upper.location=(0,0,0)
   b.context.view_layer.update()
   z=min(v.co.z for o in feet if o.vertex_groups[0].name=='Foot'+n for v in o.evaluated_get(graph).data.vertices)
   lift=.043 if (f==81 and n in ('Front.L','Rear.R')) or (f==101 and n in ('Front.R','Rear.L')) else 0.
   upper.location=upper.bone.matrix_local.to_3x3().inverted()@V((0,0,lift-z))
   upper.keyframe_insert('location',frame=f)
heights=[]""")
t=t.replace('8.9,(0,0,2.5)','11.95,(0,0,2.5)').replace('7.52,center','7.88,center').replace('7.36,center','8.46,center').replace('7.76,center','7.99,center').replace('7.92,center','7.99,center').replace('sc.cycles.samples=3','sc.cycles.samples=3;sc.cycles.max_bounces=3').replace("render('Reference',34", "render('Reference',34").replace("for name,f,v,w,t in [", "for name,f,v,w,t in [('Pounce',25,hero,9.4,center),('Stride',81,hero,8,center),")
t=t.replace('dim=(680,510)','dim=(900,675)').replace('(600,450)','(512,384)').replace('sc.render.resolution_x,sc.render.resolution_y=dim','sc.cycles.samples=4 if n=="Reference" else 2\n sc.render.resolution_x,sc.render.resolution_y=dim')
p.write_text(t)

