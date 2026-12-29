import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.274
palette={}
def paint(n,h,r=.63,e=0):
 m=b.data.materials.new(n);m.use_nodes=True
 col=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=col
 nt=m.node_tree;add=nt.nodes.new;l=nt.links.new;p=nt.nodes['Principled BSDF']
 p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=r
 if e:p.inputs['Emission Color'].default_value=col;p.inputs['Emission Strength'].default_value=e
 if r>.3:
  v=add('ShaderNodeTexCoord');v.location=(-980,0)
  a=add('ShaderNodeVectorMath');a.operation='MULTIPLY';a.inputs[1].default_value=(.38,1,1.55) if r>.5 else (1,1,1);a.location=(-790,0)
  l(v.outputs['Object'],a.inputs[0])
  noise=add('ShaderNodeTexNoise');noise.location=(-590,0);noise.inputs['Scale'].default_value=175;noise.inputs['Detail'].default_value=3;l(a.outputs[0],noise.inputs[0])
  bump=add('ShaderNodeBump');bump.location=(-230,-160);bump.inputs['Strength'].default_value=.085;bump.inputs['Distance'].default_value= .0012 if r>.5 else .0018
  l(noise.outputs[0],bump.inputs['Height']);l(bump.outputs[0],p.inputs['Normal'])
  mix=add('ShaderNodeValToRGB');mix.location=(-325,390)
  for i,f in enumerate([.74,1.07]):mix.color_ramp.elements[i].color=tuple(c*f for c in col[:3])+(1,)
  l(noise.outputs[0],mix.inputs[0]);l(mix.outputs[0],p.inputs['Base Color'])
  rng=add('ShaderNodeMapRange');rng.location=(-300,110);rng.inputs[3].default_value=r-.14;rng.inputs[4].default_value=r+.14;l(noise.outputs[0],rng.inputs[0]);l(rng.outputs[0],p.inputs['Roughness'])
 return m
bones={};meshes=[]
def bone(n,a,c,parent=None):bones[n]=(V(a)*S,V(c)*S,parent);return n
def blend(a,c,t):return {a:1-t,c:t}
def loft(n,rows,m,weights,bev=.036):
 N=len(rows[0]);L=len(rows);assert len(weights)==L
 fs=[tuple(range(N)),tuple(range((L-1)*N,L*N))]
 for i in range(L-1):
  for j in range(N):
   q=i*N+j;r=i*N+(j+1)%N;fs.append((q,r,r+N,q+N))
 me=b.data.meshes.new(n);me.from_pydata([V(p)*S for row in rows for p in row],[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 o=b.data.objects.new(n,me);sc.collection.objects.link(o);meshes.append(o);me.materials.append(m)
 for i,w in enumerate(weights):
  if isinstance(w,str):w={w:1}
  assert abs(sum(w.values())-1)<.0001
  for key,val in w.items():
   g=o.vertex_groups.get(key) or o.vertex_groups.new(name=key);g.add(list(range(i*N,(i+1)*N)),val,'REPLACE')
 if bev:
  mod=o.modifiers.new('Rolled edges','BEVEL');mod.width=S*bev;mod.segments=2;mod.angle_limit=.38;mod.harden_normals=True
  o.modifiers.new('Plane normals','WEIGHTED_NORMAL').keep_sharp=True
 return o
def ring(N=12,p=.82):
 def f(x):return math.copysign(abs(x)**p,x)
 return [(f(cos((i+.5)*2*pi/N)),f(sin((i+.5)*2*pi/N))) for i in range(N)]
def profile(n,m,w,seq,z=False,shape=ring(),be=.04):
 return loft(n,[[ (x+a*u,y+c*v,h) if z else (x,y+a*u,h+c*v) for u,v in shape] for x,y,h,a,c in seq],m,w if isinstance(w,list) else [w]*len(seq),be)

def path(n,m,w,seq,be=.028,N=10):
 rows=[]
 for i,(x,y,z,r) in enumerate(seq):
  u=(V(seq[min(i+1,len(seq)-1)][:3])-V(seq[max(0,i-1)][:3])).normalized()
  v=u.cross(V((0,1,0)) if abs(u.y)<.85 else V((1,0,0))).normalized()
  if i and v.dot(last)<0:v=-v
  if i:v=(last-u*last.dot(u)).normalized()
  last=v
  rows.append([V((x,y,z))+r*(v*a+u.cross(v)*d) for a,d in ring(N,.89)])
 return loft(n,rows,m,w if isinstance(w,list) else [w]*len(seq),be)


def panel(n,m,w,verts,y,d,be=.025):
 return loft(n,[[(x,h,z) for x,z in verts] for h in [y,d]],m,[w,w],be)
def disc(n,m,w,x,y,z,r,d,N=10):
 return panel(n,m,w,[(x+r*a,z+r*c) for a,c in ring(N,1)],y,d,.013)
def rect(x,z,w,h,k=0):
 return [(x+a*w+k*c,z+h*c) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
root=bone('Root',(0,0,0),(0,0,.4))
body=bone('Spine',(-.96,0,1.43),(.61,0,1.62),root)
neck=bone('Neck',(.6,0,1.62),(.92,0,2.72),body)
head=bone('Head',(.92,0,2.72),(1.85,0,2.65),neck)
jaw=bone('Jaw',(1.088,0,2.59),(1.94,0,2.53),head)
tail=bone('Tail',(-1.25,0,1.68),(-1.96,0,2.16),body)
wood,bark,rose,cream,hoof,ink,leaf,fern,moss,lime,red,gold,white,pink=[paint(*a) for a in [('Cedar','88503C'),('Walnut','502E25'),('Bay','A66349'),('Chamois','F5CE9F'),('Cloven','593830'),('Ebony','26171C',.24),('Birch','86B52A',.46),('Laurel','50811D'),('Ivy','365419'),('Bud','B6D93E'),('Briar','D93747',.43),('Honey','EAB749',.38),('Light','FFFAE5',.18,.5),('Tongue','E67472')]]
profile('Barrel',wood,body,[(-1.56,0,1.59,.22,.25),(-1.27,0,1.58,.5,.48),(-.8,0,1.51,.48,.43),(-.21,0,1.48,.51,.5),(.46,0,1.51,.57,.59),(.84,0,1.56,.39,.47)])
profile('Withers',bark,[body,blend(body,neck,.6),neck,neck],[(.5,0,1.36,.56,.46),(.62,0,1.82,.48,.46),(.83,0,2.39,.35,.34),(1,0,2.85,.36,.36)],True)
profile('Bib',cream,[blend(body,neck,.38),blend(body,neck,.53),blend(body,neck,.791),neck,neck],[(.754,0,1.143,.094,.078),(1.154,0,1.55,.179,.258),(1.162,0,2.115,.182,.237),(1.254,0,2.42,.19,.27),(1.22,0,2.62,.16,.3)],True)
profile('Crown',wood,head,[(.692,0,2.862,.267,.304),(.89,0,2.86,.454,.458),(1.158,0,2.851,.498,.463),(1.39,0,2.83,.427,.382),(1.58,0,2.81,.338,.222),(1.704,0,2.774,.19,.131)],shape=ring(14,.74))
# Shared lip contour. The rear cheek wraps around the hinge.
sections=[(1.177,.296,2.56,2.609,2.46),(1.32,.371,2.591,2.664,2.429),(1.458,.376,2.625,2.76,2.411),(1.572,.364,2.613,2.849,2.409),(1.702,.307,2.625,2.905,2.41),(1.812,.276,2.609,2.872,2.42),(1.872,.231,2.563,2.851,2.423),(1.939,.154,2.55,2.816,2.462),(1.981,.061,2.569,2.752,2.509)]
# Flexible cheek wall bridges the hinge, tapering at the smile corner.
rows=[]
curve=[(0,-1),(.45,-.954),(.82,-.68),(1,-.24),(1,0),(1,.24),(.82,.68),(.45,.954),(0,1)]
curve+= [(-a,d) for a,d in curve[-2:0:-1]]
for x,w,h,top,bottom in sections[:6]:
 rows.append([(x,w*a,h+abs(d)*((top if d>0 else bottom)-h)) for a,d in curve])
o=loft('Cheeks',rows,cream,[head]*len(rows),0)
g=o.vertex_groups.new(name=jaw)
bone('Smile',(1.088,0,2.59),(1.78,0,2.59),head)
sm=o.vertex_groups.new(name='Smile')
for i,v in enumerate(o.data.vertices):
 a,d=curve[i%len(curve)]
 k=min(1,max(0,.5-1.55*d))
 retract=max(0,1-abs(d)*2)*min(1,(i//len(curve))/5)
 o.vertex_groups[head].add([i],(1-k)*(1-retract),'REPLACE');g.add([i],k*(1-retract),'REPLACE');sm.add([i],retract,'REPLACE')
o.data.materials.append(bark)
for p in o.data.polygons:
 p.use_smooth=len(p.vertices)==4
 if min(p.vertices)>=5*len(curve):p.material_index=1
for upper in [True,False]:
 rows=[]
 for x,w,h,top,bottom in sections:
  if x<1.79:w*=.69;top-=.031;bottom+=.03
  edge=h+((.006 if x>1.5 else .0003) if upper else (-.006 if x>1.5 else -.0003))
  outline=[(0,0),(.84,0),(.985,.022),(1,.24),(.82,.68),(.45,.954),(0,1)]
  rows.append([(x,w*a,edge+((top if upper else bottom)-edge)*d) for a,d in outline+[(-a,d) for a,d in outline[-2:0:-1]]])
 loft('Muzzle' if upper else 'Chin',rows,cream,[head if upper else jaw]*len(rows),.002)
profile('Lip',bark,head,[(x,0,h,w*(.992 if x>1.79 else .69),.012) for x,w,h,_,_ in sections],shape=ring(12,.43),be=.004)
profile('Palate',bark,head,[(1.28,0,2.621,.206,.022),(1.463,0,2.643,.253,.03),(1.68,0,2.596,.249,.036),(1.87,0,2.571,.211,.021)])
profile('Gullet',bark,[head,blend(head,'Smile',.59),'Smile',blend('Smile',jaw,.6),jaw],[(1.73,0,2.603,.101,.204),(1.721,0,2.591,.112,.201),(1.764,0,2.574,.096,.186),(1.736,0,2.567,.121,.188),(1.739,0,2.552,.112,.191)],True,be=.004)
profile('Throat',bark,[head,blend(head,jaw,.5),jaw],[(1.315,0,2.641,.123,.224),(1.318,0,2.551,.108,.208),(1.33,0,2.46,.12,.18)],True)
for side in [-1,1]:
 path('Incisor',white,jaw,[(1.866,.061*side,2.492,.045),(1.885,.061*side,2.555,.042)],.009,8)
profile('Tongue',pink,jaw,[(1.25,0,2.56,.19,.048),(1.678,0,2.561,.205,.056),(1.833,0,2.551,.178,.031)])
profile('Nose',ink,head,[(1.864,0,2.746,.108,.071),(1.951,0,2.714,.154,.119),(2.009,0,2.705,.122,.087)],shape=[(-1,.64),(-.78,.94),(0,1),(.78,.94),(1,.64),(.88,.27),(.14,-.96),(-.14,-.96),(-.88,.27)],be=.022)
def blade(n,m,w,a,c,width,normal=(0,0,1)):
 a=V(a);d=V(c)-a;u=d.cross(V(normal)).normalized();v=u.cross(d.normalized())
 return loft(n,[[a+d*t+width*(u*x*r+v*(z*r+.29*sin(pi*t))) for x,z in [(1,0),(.35,.39),(0,.5),(-.75,.22),(-1,0),(0,-.21)]] for t,r in [(0,.31),(.33,1),(.68,.79),(1,.061)]],m,[w]*4,.022)
blade('Poll',leaf,head,(1.41,0,3.177),(1.066,0,3.45),.159)
blade('Upright leaf',fern,head,(1.072,-.142,3.212),(.874,-.197,3.648),.103,(1,0,.2))
path('Brow bud',fern,head,[(1.317,0,3.245,.096),(1.206,0,3.333,.152),(1.119,0,3.363,.093)],.017,9)
blade('Flag',rose,tail,(-1.24,0,1.64),(-2.13,0,2.43),.27,(0,-1,0))
for s,l in [(-1,'.R'),(1,'.L')]:
 ear=bone('Ear'+l,(.92,s*.36,2.99),(.67,s*.94,3.11),head)
 path('Pinna',rose,ear,[(.98,s*.347,2.964,.121),(.859,s*.682,2.951,.188),(.764,s*.93,3.027,.113),(.71,s*1.06,3.114,.022)])
 blade('Inner ear',bark,ear,(1.105,s*.516,2.918),(.813,s*1.023,3.113),.131,(1,0,.18))
 path('Hem',rose,ear,[(1.017,s*.477,3.035,.052),(1.002,s*.689,3.104,.057),(.884,s*.911,3.125,.051),(.719,s*1.057,3.122,.014)])
 def eye(n,m,x,z,r,h,d,outline=ring(14,1)):
  rows=[]
  for off,k in [(d-.052,.89),(d,1),(d+.012,.895)]:
   rows.append([(x+a*r*k+.29*off,s*(.466-.54*(x+a*r*k-1.25)+off),z+b*h*k) for a,b in outline])
  loft(n,rows,m,[head]*3,.008)
 almond=[(-.96,1),(-.53,.945),(.13,.66),(.71,.23),(1,-.33),(.859,-.635),(.29,-.91),(-.46,-.911),(-.857,-.65),(-1,-.18)]
 eye('Socket',rose,1.348,2.911,.184,.167,.016,almond)
 eye('Orbit',ink,1.348,2.924,.162,.124,.031,almond)
 eye('Iris',leaf,1.329,2.902,.074,.092,.044)
 eye('Pupil',ink,1.359,2.912,.074,.085,.057)
 eye('Glint',white,1.333,2.94,.021,.035,.074)
 eye('Spark',ink,1.38,2.874,.014,.013,.071)
 path('Brow',rose,head,[(1.048,s*.424,3.123,.032),(1.173,s*.476,3.105,.083),(1.321,s*.462,3.056,.073),(1.568,s*.284,2.927,.013)])
 path('Tine',bark,head,[(.993,s*.204,3.163,.106),(.948,s*.285,3.428,.116),(.921,s*.313,3.577,.082),(.924,s*.297,3.677,.023)])
 path('Beam',bark,head,[(.98,s*.223,3.165,.123),(.84,s*.646,3.353,.164),(.78,s*1.123,3.402,.149),(.914,s*1.597,3.312,.176),(.863,s*2.03,3.449,.19),(.914,s*2.091,3.724,.158),(.902,s*2.097,4.076,.158),(.796,s*1.973,4.303,.144),(.822,s*1.814,4.35,.135)],.032,10)
 path('Fork',wood,head,[(.825,s*.971,3.355,.121),(.919,s*1.062,3.506,.122),(.926,s*1.142,3.681,.109),(.916,s*1.129,3.808,.069),(.917,s*1.07,3.906,.024)])
 pts=[(.865,1.18,3.351,.213),(.93,1.768,3.299,.295),(.951,2.255,3.437,.261),(.989,2.347,3.645,.246),(.974,2.36,3.898,.235),(.899,2.254,4.137,.227),(.854,2.008,4.291,.201),(.819,1.745,4.35,.21)]
 path('Crozier',fern,head,[(x,s*y,z,r) for x,y,z,r in pts],.043,9)
 path('Briar collar',moss,head,[(.835,s*1.91,4.302,.219),(.807,s*1.716,4.358,.223)],.025,8)
 for j,dy,dz in [(1,.037,-.652),(2,.512,-.31),(4,.49,.137),(5,-.132,.509)]:
  x,y,z,r=pts[j]
  path('Thorn',red,head,[(x,s*y,z,.13),(x+.024,s*(y+dy*.39),z+dz*.39,.164),(x+.082,s*(y+dy),z+dz,.018)],.021,8)
 path('Inward barb',red,head,[(.953,s*2.12,3.594,.107),(1.031,s*2.003,3.658,.099),(1.062,s*1.846,3.798,.013)],.014,7)
 path('Bark tip',wood,head,[(.822,s*1.812,4.35,.16),(.836,s*1.549,4.41,.137),(.824,s*1.13,4.477,.019)],.018,8)
 for j in [4,7]:
  x,y,z,r=pts[j]
  blade('Sprout',leaf,head,(x+.129,s*y,z-.107),(x+.21,s*(y-.149),z+.35),.104,(1,0,0))
 path('Vine clasp',moss,head,[(.974,s*2.233,3.441,.275),(.988,s*2.303,3.55,.271)],.022,8)
 path('Burr',gold,head,[(1.136,s*1.695,3.349,.148),(1.231,s*1.682,3.372,.143)],.022,4)
 for i,(x,y,z) in enumerate([(.754,.65,1.284),(.918,.713,1.436),(.438,.794,1.485),(.04,.647,1.56)]):
  blade('Ruff',leaf if i%2 else fern,body,(.663,s*.278,2.035),(x,s*y,z),.281,(.27,s,.23))
 for i in range(4):
  x=.3-i*.446
  blade('Mantle',leaf if i%2 else fern,body,(x,s*.066,2.035),(x-.54,s*.59,1.505+.119*i),.301)
 blade('Tail leaf',fern,tail,(-1.24,s*.12,1.823),(-1.94,s*.27,1.914),.21)
 for front in [True,False]:
  k=('Front' if front else 'Rear')+l
  y=s*.49
  x=.53 if front else -1.104
  j=.805 if front else -1.502
  u=1.04 if front else -1.87
  up=bone('Upper'+k,(x,y,1.588),(j,y,.81),body)
  low=bone('Lower'+k,(j,y,.81),(u,y,.316),up)
  foot=bone('Foot'+k,(u,y,.316),(u+.22,y,.122),low)
  profile('Shank'+k,wood,[low,low,blend(up,low,.66),blend(up,low,.22),up,up,up],[(u,y,.23,.19,.166),(u,y,.392,.222,.18),(j,y,.747,.235,.211),(j,y,.88,.23,.214),(x+.061,y,1.105,.288 if front else .382,.261),(x,y,1.557,.34 if front else .391,.285),(x,y,1.791,.21,.21)],True,ring(10,.68))
  profile('Heel'+k,hoof,foot,[(u+.043,y,0,.304,.242),(u+.042,y,.117,.288,.239),(u,y,.328,.252,.215)],True,ring(10,.6))
  for q in [-1,1]:
   profile('Cleft',bark,foot,[(u+.202,y+q*.12,0,.174,.109),(u+.14,y+q*.107,.282,.141,.092)],True,ring(8,.61),.021)
  panel('Knee shield',cream if front else fern,low,rect(j,.791,.134,.13,-.06),y+s*.13,y+s*.236)
  if front:
   path('Gold shoot',gold,up,[(.82,y+s*.224,1.01,.011),(.776,y+s*.257,1.202,.034),(.702,y+s*.269,1.16,.012)],.009,7)
   continue
  panel('Scute',fern,up,rect(x,1.427,.166,.15,.036),y+s*.225,y+s*.317)
  panel('Amber',gold,up,rect(x,1.427,.083,.069,.02),y+s*.301,y+s*.339)

for s in [-1,1]:
 blade('Chest plume',fern,body,(.84,.39*s,2.008),(.91,.787*s,1.339),.237,(.32,s,.36))
 blade('Shoulder plume',leaf,body,(.73,.389*s,2.07),(.915,.935*s,1.326),.246,(.65,s,.65))
 blade('Shoulder vein',lime,body,(.84,.69*s,1.895),(.95,.924*s,1.504),.042,(.65,s,.65))
 blade('Flank',fern,body,(.395,.324*s,2.068),(-.174,.731*s,1.421),.231,(0,s,.45))
 blade('Tip',leaf,body,(-.77,.083*s,1.89),(-1.43,.24*s,2.352),.177,(0,s,.34))
 blade('Tail fork',rose,tail,(-1.57,.03*s,1.789),(-2.16,.019*s,2.071),.152,(0,s,.5))
 panel('Enamel',cream,up,rect(x,1.421,.049,.033,.014),y+s*.326,y+s*.35,.01)
 blade('Collar leaf',fern,body,(.576,s*.322,2.074),(.086,s*.791,1.348),.287,(.23,s,.52))
 blade('Bud stripe',gold,body,(.464,s*.605,1.941),(.283,s*.824,1.645),.07,(.23,s,.52))
 blade('Neck sprig',leaf,neck,(.595,s*.201,2.39),(.356,s*.28,2.165),.094,(0,s,.3))
for o in meshes:
 if o.name in ('Withers','Bib'):
  for v in o.data.vertices:
   t=max(0,min(1,(v.co.z/S-1.52)/1.07))
   v.co.x+=S*(.123-.215*t)
 if o.name.split('.')[0] in ('Crozier','Thorn','Sprout','Burr','Beam','Fork'):
  for v in o.data.vertices:v.co.y*=1.016
 if o.vertex_groups[0].name in ('Head','Jaw','Ear.L','Ear.R') and o.name.split('.')[0] not in ('Crozier','Thorn','Sprout','Burr','Beam','Fork','Tine','Briar collar','Bark tip','Inward barb','Vine clasp'):
  center=V((1.1,0,2.86))*S
  for v in o.data.vertices:v.co=center+1.118*(v.co-center)
arm=b.data.armatures.new('Bramblehorn locomotion');rig=b.data.objects.new('Bramblehorn',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']=5;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.47'
for i,dist in enumerate((0,-.307,-.186)):
 d=pb['Smile'].driver_add('location',i).driver
 v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression=f'opening*{dist*S}'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)

for f,label,tilt,curl,gape in [(1,'Rest',0,0,0),(12,'Brace',3,-6,0),(25,'Bellow',-10,-39,1),(36,'Impact',4,-12,.4),(46,'Recover',0,0,0),(61,'Greet',-5,-13,.12),(73,'Settle',0,0,0),(85,'Stride',3,-6,0),(97,'Pass',0,0,0),(109,'Stride B',3,-6,0),(121,'Idle',0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(gape);rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,tilt*.7,f);rot(neck,tilt*.3,f,(0,1,0))
 if f==85:rot(head,-9,f,(0,0,1))
 rot(tail,curl*.65,f)
 for side,l in [(-1,'.R'),(1,'.L')]:
  rot('Ear'+l,-tilt*side,f,(1,0,0))
  for name in ['Front','Rear']:
   k=name+l;step=1 if (f==85 and side<0 or f==109 and side>0)==(name=='Front') and f in (85,109) else 0
   rot('Upper'+k,(14 if name=="Rear" else -57)*step,f);rot('Lower'+k,(9 if name=="Rear" else 136)*step,f);rot('Foot'+k,(-23 if name=="Rear" else -38)*step,f)
# Offset the shoulder as the foreleg folds, keeping the toe off the floor.
for l,peak in [('.R',85),('.L',109)]:
 p=pb['UpperFront'+l]
 for f in [1,peak-12,peak-8,peak-5,peak,peak+5,peak+8,peak+12]:
  h={8:.103,5:.094}.get(abs(f-peak),0)
  p.location=p.bone.matrix_local.to_3x3().inverted()@V((0,0,h*S))
  p.keyframe_insert('location',frame=f)
sc.frame_set(1)
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.81,.86,1.05);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=False;floor.location.z=-.002
paper=paint('Sweep','F3F7FF',.3,.15);floor.data.materials.append(paper);floor.is_shadow_catcher=True
for loc,power,size,color in [((4,5,10),1250,5,(1,.86,.78)),((-6,-4,7),450,5,(.69,.8,1)),((8,3,4),430,5,(1,.87,.76)),((-3,-4,10),1420,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.08
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 if n!='Reference':floor.hide_render=True
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (720,540)
  sc.cycles.samples=5 if n=='Reference' else 3
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(20,-23,2);center=(.58,0,2.33)
b.ops.object.select_all(action='DESELECT')
for ob in meshes:
 ob.select_set(True)
b.context.view_layer.objects.active=meshes[0]
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT')
b.ops.uv.smart_project(angle_limit=1.16,island_margin=.002)
b.ops.object.mode_set(mode='OBJECT')
b.ops.object.select_all(action='DESELECT')
rig.select_set(True);b.context.view_layer.objects.active=rig
b.context.preferences.filepaths.save_version=0
sc.render.resolution_x=1280;sc.render.resolution_y=960
sc.frame_set(1);view(hero,6.98,center)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(-5+x/S,y/S,(z)/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True

b.ops.wm.save_as_mainfile(filepath=str(out/'Bramblehorn.blend'))
if '--scene' in sys.argv:sys.exit(0)

if '--mouth' in sys.argv:
 floor.hide_render=True
 render('Bite',25,(12,-23,1),2.66,(1.34,0,2.88))
 sys.exit()
render('Reference',85,hero,6.98,center)
if '--quick' in sys.argv:sys.exit()
render('Neutral',1,hero,6.98,center)
render('Side',1,(0,25,1),7.21,(0,0,2.33))
render('Front',1,(25,0,1),9.27,(0,0,2.33))
render('Rear',1,(-25,0,1),9.27,(0,0,2.33))
render('Closed',1,hero,2.66,(1.34,0,2.88))
floor.hide_render=True
render('Bite',25,(12,-23,1),2.66,(1.34,0,2.88))
floor.hide_render=False
render('Combat',12,hero,6.98,center)
render('Stride',85,hero,6.98,center)
render('Icon',1,hero,6.98,center,(152,114))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-24,1),10,(-1.67,0,3.09))

