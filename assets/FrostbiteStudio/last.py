from pathlib import Path
p=Path('frost.py')
t=p.read_text().replace('(-1.324,s*1.054,1.743),(-1.175,s*1.129,1.535),.057,.063','(-1.327,s*.978,1.847),(-1.183,s*1.111,1.476),.071,.085')
t=t.replace("path('Luminous cuff',gem,low,[(.908,s*.562,.629,.392),(.94,s*.562,.555,.402)]","path('Luminous cuff',gem,low,[(.853,s*.562,.722,.453),(.897,s*.562,.642,.463)]")
t=t.replace('(.999,.972*s,.56),(.684,1.095*s,1.207),.186,.142','(.903,.952*s,.687),(.733,1.104*s,1.306),.226,.192').replace('(.933,1.088*s,.574),(.79,1.173*s,1.044),.071,.048','(.9,1.032*s,.702),(.776,1.194*s,1.146),.099,.066')
t=t.replace("v.co.z*=1.23","v.co.z*=1.14;v.co.x-=(x-1)*.134*S")
t=t.replace("1.14*(v.co-pivot)","1.085*(v.co-pivot)")
t=t.replace("if f==34:angles=(29,-11,-18) if rear else (9,-36,27)","if f==34:angles=(33,-14,-19) if rear else (11,-30,19)")
t=t.replace("if f==34 and s>0:angles=(4,0,-4) if rear else (-12,-18,30)","if f==34 and s>0:angles=(3,0,-3) if rear else (-18,-16,34)")
t=t.replace("band(plume,gem,[2,4,7],10)","""band(plume,gem,[2,4,7],10)
for v in plume.data.vertices:
 k=v.index//10
 v.co.x-=S*[0,.218,.394,.521,.673,.692,.649,.572,.441,.338,.31,.263][k]
 v.co.z-=S*[0,.12,.196,.23,.195,.132,.05,0,0,0,0,0][k]
for n in chain:
 for v in bones[n][:2]:
  if v.x< -1.5*S:v.x-=S*.54""")
t=t.replace("(-1.69,1.67,.27,.36)","(-1.69,1.67,.4,.49)")
t=t.replace("(.22,.26,.49)","(.24,.3,.54)").replace('1.46\ndef view','1.195\ndef view')
t=t.replace('sc.cycles.max_bounces=3','sc.cycles.max_bounces=4')
t=t.replace("pt(-.194,.71,3.18)","pt(-.262,.71,3.068)").replace("pt(-.124,.005,.015)","pt(-.108,.005,.015)")
t=t.replace("pt(.29,1.48,4.89)","pt(.29,1.48,4.89)").replace("pt(.96,1.028,4.872)","pt(.88,1.079,4.849)")
t=t.replace("pt(.412,1.48,4.979)","pt(.412,1.48,4.979)")
t=t.replace("pt(-.31,1.72,5.16)","pt(-.31,1.72,5.16)")
t=t.replace("for o in meshes:\n o.parent=rig", """for o in meshes:
 if o.name.startswith(('Haunch','Shoulder','Torso','Ringtail','Crystal toe','Cranium','Paw','Chin','Saber','Whisker pad','Wing hook','Toe','Ruff','Alula','Vambrace','Hock','Forearm')):
  for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
  for mod in list(o.modifiers):
   if mod.type=='WEIGHTED_NORMAL':o.modifiers.remove(mod)
 o.parent=rig""")
t=t.replace('paint(\'Frostfire\', \'1CB9FF\',.26,.72)',"paint('Frostfire', '1CB9FF',.27,.99)")
t=t.replace("rot('Fan'+l,s*({12:-9,25:12,42:-17}","rot('Fan'+l,s*({12:-9,25:12,42:-17}")
t=t.replace("('Front',1,(25,0,1),11.95","('Front',1,(25,0,1),11.55")
t=t.replace("('Rear',1,(-25,0,1),11.95","('Rear',1,(-25,0,1),11.55")
t=t.replace('dim=(704,528)','dim=(1060,795)').replace('samples=3 if n==','samples=6 if n==')
t=t.replace("('Icon',25,hero","('Icon',34,hero")
t=t.replace("('Pounce',25,hero", "('Pounce',25,hero")
t=t.replace("('Stride',81,hero", "('Stride',81,hero")
t=t.replace("('Face',1,(19,-22,2),3.88","('Face',1,(19,-22,2),4.29")
t=t.replace("('Open',34,(21,-16,1),3.99","('Open',34,(21,-16,1),4.39")
t=t.replace('sc.frame_set(1);view(hero,7.88','sc.frame_set(1);view(hero,7.99')
p.write_text(t)

