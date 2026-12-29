from pathlib import Path
t=Path('baseline.py').read_text()
def sub(a,b):
 global t
 assert a in t,a
 t=t.replace(a,b)
def splice(a,b,s):
 global t
 i=t.index(a);t=t[:i]+s+t[t.index(b,i):]
sub('14,-24,1.96','17,-24,2.15')
sub('-.16,0,2.49','-.02,0,2.52')
sub('7.99,center','7.96,center')
sub('(.81,.86,1.05)','(.31,.39,.71)')
sub('(-6,-4,7),450','(-6,-4,7),730')
sub('(8,3,4),430','(8,-4,6),420')
sub('(4,5,10),1250','(3,2,10),1460')
sub('1.33\ndef view','1.46\ndef view')
sub('175;','112;')
sub('=.085;', '=.038;')
sub('102759','153476')
sub('16418F','2551A0')
sub('1.08*','1.14*')
sub('(.29,1),(.64,.72)','(.32,1),(.65,.69)')
sub('for j in range(3):\n tuft(\'Crest','for j in range(0):\n tuft(\'Crest')
sub("tuft('Temple stripe',blue","tuft('Temple stripe',snow")
sub('1.378,s*.946,2.908','1.42,s*.86,2.957')
sub('1.736,s*.706,3.404','1.557,s*.706,3.367')
sub('2.508,s*.421,3.017,.047','2.508,s*.421,3.057,.068')
sub('2.193,2.958,.259,.227','2.193,2.958,.267,.196')
sub('2.175,2.955,.127,.127','2.175,2.955,.141,.131')
sub('2.211,2.982,.091,.105','2.235,2.982,.077,.096')
sub('1.22,s*.37,3.986','1.38,s*.37,3.814')
sub("tuft('Blaze',sky","tuft('Blaze',snow")
sub('(.16-j*.14,(.69+j*.08)*s,4.04-j*.43)','(.035-j*.125,(.69+j*.08)*s,4.086-j*.406)')
sub('1.851,s*.371,2.564','1.864,s*.437,2.564')
sub('1.414,s*.692,1.554','1.465,s*.786,1.992')
sub('1.729,s*.209,1.69','1.729,s*.209,1.952')
sub('2.236,.482,1.471','2.26,.482,1.39')
sub('2.314,.494,1.604','2.329,.494,1.548')
sub('0.615','0.735')
sub('(.91,1.875,.764,.94)','(.91,1.875,.764,.94)')
sub('band(barrel,gem,[4,6,8],16)','band(barrel,gem,[4,6],16)\nfor v in barrel.data.vertices:\n h=v.co.z/S;v.co.x+=S*.31*(h-2);v.co.z-=S*max(0,-v.co.x/S)*.13')
sub('if face.center.z<1.71*S','if face.center.z<1.63*S')
sub('y=s*.562','y=s*.562')
sub('v=13 if rear else -6','v=16 if rear else 5')
sub('if f==34 and s>0:angles=(v*1.6 if rear else -23,0,-v*1.6 if rear else 23)',"""if f==34:angles=(23,-7,-16) if rear else (13,-34,21)
   if f==34 and s>0:angles=(4,0,-4) if rear else (-12,-18,30)""")
sub("profile('Haunch',blue","profile('Haunch',fur")
sub("tuft('Flank stripe',snow","tuft('Flank stripe',deep")
sub('(-1.166,s*1.027,1.444)','(-1.166,s*1.034,1.384)')
sub("tuft('Hip ice',sky","tuft('Hip ice',gem") if "tuft('Hip ice',sky" in t else None
sub("band(meshes[-1],snow,[3],12)","band(meshes[-1],snow,[3,4,5],12)")
splice("   path('Shoulder arc'", "   path('Forearm'", """   path('Shoulder arc',gem,up,[(1.255,s*.61,1.695,.024),(1.196,s*.83,1.944,.05),(1.071,s*.925,2.043,.06),(.884,s*.965,2.114,.056),(.664,s*.916,2.057,.054),(.514,s*.828,1.934,.048),(.394,s*.666,1.812,.014)],.009)
""")
splice("   band(meshes[-1],sky,[2],12)","paints=", """   claw=profile('Crystal toe',blue,foot,[(tx+.065,ty,.141,.126*w,.147),(tx+.186,ty,.146,.155*w,.151),(tx+.269,ty,.128,.128*w,.129),(tx+.305,ty,.103,.091*w,.098),(tx+.313,ty,.078,.058*w,.065)],be=.009)
   band(claw,gem,[2,3],12)
   tuft('Paw flare',light,foot,(tx+.257,ty,.211),(tx+.315,ty,.108),.067,.018,(1,0,.4))
""")
sub("for j in range(3):\n  tuft('Dorsal'", "for j in range(3):\n  tuft('Dorsal'")
sub("for o in meshes:\n key=", """for o in meshes:
 key=o.vertex_groups[0].name
 if 'Front.' in key or 'Rear.' in key:
  side=1 if key.endswith('.L') else -1
  for v in o.data.vertices:
   x,y,z=v.co/S
   v.co.y+=side*S*(.13+.163*max(0,1-z/1.94))
   if 'Rear' in key:
    v.co.x-=.17*S
    v.co.z*=.877
   elif o.name.startswith(('Guard crest','Inlay')):
    v.co.y-=side*.06*S
for n,(a,c,p) in list(bones.items()):
 if 'Front.' in n or 'Rear.' in n:
  for v in [a,c]:
   v.y+=(1 if n.endswith('.L') else -1)*S*(.13+.163*max(0,1-v.z/S/1.94))
   if 'Rear' in n:v.x-=.17*S;v.z*=.877
for o in meshes:
 key=""")
sub("pt(-.12,1.63,4.89)","pt(.47,1.44,4.89)")
sub('pt(-.49,1.81,5.12)','pt(-.16,1.69,5.145)')
sub('pt(-.21,1.69,5.05)','pt(.27,1.59,5.054)')
sub('pt(.18,1.57,4.998)','pt(.621,1.28,5.007)')
sub('pt(.42,1.57,4.92)','pt(.79,1.151,4.977)')
sub('pt(.55,1.59,4.82)','pt(.96,1.028,4.872)')
sub('pt(-.36,1.14,3.86)','pt(.01,1.14,3.86)')
sub('pt(-.21,1.46,4.53)','pt(.306,1.36,4.53)')
sub('pt(-.32,-.23,.13)','pt(.005,.005,.015)')
sub('pt(-.67,5.37,3.46)','pt(-.29,4.98,3.54)')
sub('pt(-1.64,4.02,2.25)','pt(-.87,3.59,2.24)')
sub('pt(-1.26,2.36,2.56)','pt(-.56,2.22,2.49)')
sub('pt(-.27,.26,.51)','pt(-.21,.41,.57)')
sub("for s,l in [(-1,'.R'),(1,'.L')]:\n def pt", """sail=paint('Frostfire', '1CB9FF',.26,.72)
nt=sail.node_tree
attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Ice'
for sock in ['Base Color','Emission Color']:nt.links.new(attr.outputs[0],nt.nodes['Principled BSDF'].inputs[sock])
for s,l in [(-1,'.R'),(1,'.L')]:
 def pt""")
splice("  for m in paints[1:]",'  if not i:',"""  o.data.materials[0]=sail
  ca=o.data.color_attributes.new(name='Ice',type='FLOAT_COLOR',domain='POINT')
  for v in o.data.vertices:
   u=min(v.index%22,21-v.index%22)/10
   ix=max(0,min(15,round((v.index//22)*.89+1.7*sin(pi*u))))
   ca.data[v.index].color=paints[ix].diffuse_color
  for f in o.data.polygons:f.use_smooth=True
""")
sub('(.109 if i==3 else .074)','(.093 if i==3 else .065)')
sub('(.32*t**3','(.38*t**3')
sub('else .026 if not j else .021','else .021 if not j else .016')
sub("(.22","(.22") if '(.22' in t else None
sub("navy=paint","navy=paint")
sub("  if not i:\n   for v", "  if not i:\n   for v")
sub("dim=(900,675)","dim=(640,480)")
sub("sc.cycles.samples=4 if n==", "sc.cycles.samples=3 if n==")
Path('frost.py').write_text(t)


