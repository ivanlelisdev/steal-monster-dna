from pathlib import Path
p=Path('../IcefangStudio')
for file in ['export','validate','check']:
 t=(p/(file+'.py')).read_text().replace('Icefang','Frostbite').replace('==22','==28').replace('(-.5,0,1.92)','(-.4,0,2.49)').replace('ortho_scale=2.5','ortho_scale=2.84')
 Path(file+'.py').write_text(t)
t=(p/'ice.py').read_text().replace('Icefang','Frostbite').replace("rig['species']=18","rig['species']='Frostbite'")
i=t.index('plume=');j=t.index('for s,l',i)
t=t[:i]+"""plume=path('Ringtail',deep,[a,a,a,blend(a,c,.55),c,c,c,blend(c,e,.65),e,e,e,e],[(-1.32,0,1.63,.196),(-1.77,-.16,1.26,.202),(-2.031,-.36,1.13,.204),(-2.28,-.51,1.14,.205),(-2.461,-.58,1.287,.217),(-2.496,-.61,1.519,.214),(-2.43,-.644,1.747,.204),(-2.212,-.676,1.952,.199),(-2.05,-.688,2.061,.194),(-1.767,-.679,2.149,.187),(-1.592,-.657,2.182,.122),(-1.482,-.624,2.23,.023)],.019,10)
band(plume,gem,[2,4,7],10)
"""+t[j:]
t=t.replace('(-2.33,2.18)','(-2.28,1.14)').replace('(-3.32,1.83)','(-2.21,1.95)').replace('(-4.02,2.13)','(-1.48,2.23)')
for a,b in [('Torso\',fur',"Torso',deep"),('327DD1','16418F'),('214981','102759'),('69C7FF','62DBFF'),('band(barrel,blue','band(barrel,gem'),("Brow',blue","Brow',snow"),("Haunch',fur","Haunch',blue"),("Hock',fur","Hock',deep"),("Shoulder',fur","Shoulder',deep"),('band(meshes[-1],blue','band(meshes[-1],snow'),('if j or rear:', 'if True:'),("Claw',blue","Claw',gem"),('1.21*','1.08*'),('if f==25:', 'if False:'),('15,-24,.75','17,-24,1.96'),('-.482,0,1.81','-.29,0,2.5'),('7.72','7.52'),('5.7,(0,0,1.96)','8.9,(0,0,2.5)'),('5.72,(0,0,1.96)','8.9,(0,0,2.5)'),('Reference\',25',"Reference',34")]:t=t.replace(a,b)
t=t.replace('  for rear in [True,False]:',"""  rot('Wing'+l,s*({12:-9,25:12,34:0,42:-13,51:6}.get(f,0)),f,(1,0,0))
  rot('Carpal'+l,s*({12:-9,25:9,42:-7}.get(f,0)),f,(0,0,1))
  rot('Fan'+l,s*({12:-9,25:12,42:-17}.get(f,0)),f,(1,0,0))
  for rear in [True,False]:""")
t=t.replace('   angles=(13*swing,-24*swing,11*swing)',"""   v=8 if rear else -10
   angles=(v+13*swing,-24*swing,-v+11*swing)
   if f==34 and s>0:angles=(v*1.86,0,-v*1.86)""")
t=t.replace('for o in meshes:\n key=',"""paints=[paint('Aurora %02d'%k,h,.36,.24+.04*k) for k,h in enumerate('0A2868 0B378E 0746AB 0759C6 0068E3 0077E9 0088F2 0099FF 00AAFF 00BCFF 08CDFF 16DAFF 2AE6FF 4FEFFF 6CF9FF 98FFFF'.split())]
"""+Path('wings.py').read_text()+'\nfor o in meshes:\n key=')
Path('frost.py').write_text(t)

