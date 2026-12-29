from pathlib import Path
p=Path('frost.py')
t=p.read_text()
for a,b in [('pt(-1.54,1.56,2.56)','pt(-.96,2.15,2.56)'),('pt(-2.14,2.87,2.29)','pt(-1.26,3.57,2.26)'),('pt(-1.96,3.97,3.39)','pt(-.47,4.55,3.47)'),('pt(.09,.5,.57)','pt(-.37,.51,.51)'),('pt(-.06,.31,.75)','pt(-.31,.31,.75)'),('pt(-.12,1.63,4.89)','pt(-.12,1.63,4.89)'),('17,-24,1.96','14,-24,1.96'),('-.29,0,2.5','-.16,0,2.49'),('7.32,center','7.76,center'),('v=8 if rear else -10','v=13 if rear else -6'),('v*1.86','v*1.6 if rear else -23'),(',-v*1.86',',-v*1.6 if rear else 23'),('Hip ice\',sky',"Hip ice',snow"),('Flank stripe\',blue',"Flank stripe',snow"),('(.758+j*.117','(.758+j*.117'),('Claw\',gem',"Claw',sky"),('(.89','(.89'),('2.163,3.025,.032,.047','2.163,3.025,.039,.047'),('(.491,1.018*s','(.491,1.018*s'),('d*.018','d*.012'),('0.515','0.615'),('Brow\',snow',"Brow',snow"),('2.342,0,2.493','2.342,0,2.493')]:t=t.replace(a,b)
t=t.replace(' me=b.data.meshes.new(n)',""" if n.startswith('Frostfire sail'):
  fs=fs[2:]+[(base+j,base+j+1,base+N-2-j,base+N-1-j) for base in [0,(L-1)*N] for j in range(N//2-1)]
 me=b.data.meshes.new(n)""").replace('(f.index-2)//22','min(v//22 for v in f.vertices)')
t=t.replace("   if False:",'   if f==25:').replace("   if f==25:\n    angles=", "   if f==25:\n    angles=")
t=t.replace('  for j in range(2):panel',"""  path('Shoulder arc',gem,up,[(1.22,s*.69,1.65,.037),(1.13,s*.86,2.021,.048),(.901,s*.91,2.186,.064),(.636,s*.85,2.131,.054),(.473,s*.762,1.944,.021)],.009)
   for j in range(2):panel""")
t=t.replace("   path('Hock'", """   tuft('Snow curl',snow,up,(-.843,s*.863,1.186),(-1.373,s*.971,1.972),.296,.18,(0,s,.15))
   path('Hock'""")
t=t.replace("   if True:", """   band(meshes[-1],gem,[1],12)
   if True:""")
t=t.replace("  o=loft('Frostfire sail'", "  o=loft('Frostfire sail'")
t=t.replace("for curve in rig.animation_data", "for curve in rig.animation_data")
p.write_text(t)

