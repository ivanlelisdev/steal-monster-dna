from pathlib import Path
t=Path('../frost.py').read_text()
def change(a,b):
 global t
 assert a in t,a
 t=t.replace(a,b)
i=t.index("   tuft('Flank stripe'");j=t.index("   path('Hock'",i)
t=t[:i]+"""   meshes[-1].data.materials[0]=deep
   # Swept nacre spiral set into the outer haunch.
   curve=[(-1.592,1.88,.019),(-1.573,1.603,.097),(-1.428,1.342,.174),(-1.201,1.223,.219),(-.938,1.281,.219),(-.751,1.496,.185),(-.716,1.759,.155),(-.82,1.956,.133),(-1.01,2.012,.115),(-1.161,1.921,.096),(-1.206,1.781,.072),(-1.132,1.661,.041),(-1.064,1.643,.009)]
   rs=[]
   for k,(x,z,r) in enumerate(curve):
    a=curve[max(0,k-1)];c=curve[min(len(curve)-1,k+1)]
    u=V((a[1]-c[1],0,c[0]-a[0])).normalized()
    cy=.991-.43*(x+1.105)**2-.58*(z-1.576)**2
    rs.append([V((x,s*(cy+v*.124),z))+u*r*h for h,v in [(1,0),(.78,.67),(.14,1),(-.64,.79),(-1,.3),(-.87,-.88),(.74,-.85)]])
   curl=loft('Glacier spiral'+l,rs,snow,[up]*len(rs),.013)
   for f in curl.data.polygons:f.use_smooth=len(f.vertices)==4
""" +t[j:]
change("def pt(x,y,z):return V((x,y*s,z))","def pt(x,y,z):return V((x,y*s,z))")
change("pt(-.846,2.12,2.49),pt(-1.384,3.69,2.24),pt(-.56,5.178,3.54)","pt(-1.38,1.89,2.67),pt(-2.29,2.74,2.22),pt(-2.61,3.28,3.377)")
change("pt(-.31,.31,.75),pt(-.21,.41,.57)","pt(-.49,.19,.594),pt(-.27,.24,.566)")
change('V((d*.012,0,0))','V((d*.012,d*s*.014,0))')
change('(*pt(.621,1.28,5.007),.158),(*pt(.79,1.151,4.977),.091),(*pt(.913,1.031,4.807),.016)','(*pt(.493,1.195,5.032),.151),(*pt(.571,.91,4.955),.092),(*pt(.614,.704,4.82),.012)')
change("for j in range(0):","""tuft('Crown crystal',sky,head,(2.211,0,3.283),(1.027,0,4.095),.235,.238)
tuft('Diamond glint',gem,head,(2.153,0,3.407),(1.178,0,4.049),.075,.108)
for j in range(3):
 tuft('Nuchal fan',snow,neck,(1.514-.243*j,0,3.414-.195*j),(.304-.233*j,0,3.702-.42*j),.39,.25)
for j in range(0):""")
change(" tuft('Blade',snow", """ tuft('Cheek blade',snow,head,(1.916,s*.594,2.865),(1.19,s*1.379,2.91),.224,.172,(1,s,.36))
 tuft('Cheek fan',snow,head,(1.871,s*.649,2.751),(1.201,s*1.286,2.355),.197,.171,(1,s,.3))
 tuft('Blade',snow""")
change("tuft('Dorsal',blue,body,(.28-.36*j,.13*s,2.583-.13*j),(-.51-.32*j,.17*s,2.933-.22*j),.164,.13)","tuft('Dorsal',blue,body,(.435-.21*j,.14*s,2.591-.089*j),(-.212-.143*j,.28*s,2.921-.168*j),.168,.114)")
change("band(barrel,gem,[4,6],16)","band(barrel,gem,[2,4,6],16)")
change('h=v.co.z/S;v.co.x+=S*.31*(h-2)','h=v.co.z/S;v.co.x+=S*(.19*(h-2)-.34*max(0,h-1.81)*(1-abs(v.co.y/S)*1.42))')
change("if face.center.z<1.63*S","if face.center.z<1.65*S")
change("(-1,1.744,.621,.726),(-.73,1.78,.59,.72)","(-.969,1.744,.621,.726),(-.807,1.78,.59,.72)")
change("(.14,1.86,.66,.834),(.38,1.87,.708,.867)","(.14,1.86,.66,.834),(.29,1.87,.708,.867)")
change("pt(-1.91,3.13,3.1)","pt(-2.29,2.74,2.22)")
change('v.co.y+=side*S*(.13+.163*max(0,1-z/1.94))','v.co.y+=side*S*(.13+.163*max(0,1-z/1.94))')
change("if '--quick' in sys.argv:sys.exit()", "if '--quick' in sys.argv:sys.exit()")
change("11.55,(0,0,2.5)","7.95,(0,0,2.5)")
change("('Front',1","('Top',34,(0,0,25),9.25,(0,0,1.9)),('QuarterRear',34,(-17,-24,4),8.25,(0,0,2.52)),('Front',34")
change("('Side',1","('Side',34")
change("('Rear',1","('Rear',34")
change('cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S','cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S\n if pos==(0,0,25):cam.rotation_euler=(0,0,-pi/2)')
change("render('Reference',34,hero,7.97,center)","""if '--preview' in sys.argv:
 for n,v in [('Side',(0,-25,1)),('Reference',hero),('Front',(25,0,1)),('Top',(0,0,25)),('Rear',(-25,0,1)),('QuarterRear',(-17,-24,4))]:
  render(n,34,v,9.4 if n=='Top' else 8.2,center,(396,297))
 sys.exit()
render('Reference',34,hero,7.97,center)""")
change("samples=5 if n=='Reference' else 2","samples=1 if '--preview' in sys.argv else 5 if n=='Reference' else 2")
Path('frost.py').write_text(t)

