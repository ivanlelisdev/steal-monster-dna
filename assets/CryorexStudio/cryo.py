import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.321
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
rock,plate,rim,dark,boneM,gold,stud,claw,tooth,oral,tongue,amber,hot,glint=[paint(*a) for a in [('Ocean','1B2141'),('Shale','303963',.41),('Cobalt','46578B',.43),('Sockets','060C27'),('Mandible','829BCD',.46),('Ventral','58729D',.5),('Veins','00CFFF',.28,2),('Horn','FFE1C1',.41),('Enamel','FFE4C9',.4),('Gums','400D22'),('Tongue','BB3950'),('Iris','0098D8',.24,.7),('Core','00FFFF',.25,1.2),('Catchlight','FFFFEB',.2,3)]]
body=bone('Spine',(-.6,0,1.83),(.47,0,2.45),root)
neck=bone('Neck',(.47,0,2.45),(1.23,0,3.39),body)
head=bone('Head',(1.23,0,3.39),(2.8,0,3.8),neck)
jaw=bone('Jaw',(1.59,0,2.48),(3,0,2.48),head)
def shell(n,m,k,seq,bottom=None,be=.04):
 o=profile(n,m,k,[(x,0,z,w,h) for x,z,w,h in seq],be=be)
 if bottom:
  o.data.materials.append(bottom)
  for p in o.data.polygons:
   if p.normal.z<-.31:p.material_index=1
 return o
shell('Cranium',plate,head,[(1.21,2.72,.42,.3),(1.48,2.83,.68,.49),(1.84,2.86,.79,.49),(2.17,2.82,.68,.38),(2.55,2.82,.54,.33),(2.89,2.81,.49,.31),(3.1,2.68,.4,.18)],be=.059)
shell('Maxilla',plate,head,[(1.45,2.61,.62,.15),(1.93,2.57,.8,.117),(2.38,2.63,.68,.13),(2.83,2.69,.57,.18),(3.09,2.64,.41,.14)])
shell('Palate',oral,head,[(1.56,2.5,.5,.13),(2.2,2.52,.62,.11),(2.85,2.53,.46,.095),(3.03,2.51,.36,.07)])
shell('Chin',boneM,jaw,[(1.44,2.36,.48,.19),(1.64,2.31,.715,.273),(1.95,2.25,.735,.246),(2.38,2.26,.61,.18),(2.84,2.3,.51,.17),(3.05,2.34,.4,.15)])
shell('Lower gum',oral,jaw,[(1.57,2.36,.55,.13),(2.14,2.4,.62,.09),(2.76,2.41,.47,.065),(2.99,2.41,.38,.05)])
shell('Tongue',tongue,jaw,[(1.59,2.44,.26,.094),(2.05,2.51,.35,.167),(2.43,2.51,.34,.134),(2.77,2.45,.24,.057)])
profile('Pharynx',oral,[jaw,blend(jaw,head,.5),head],[(1.96,0,2.3,.259,.5),(1.94,0,2.48,.262,.51),(1.95,0,2.66,.29,.53)],True)
for s in (-1,1):
 def pad(n,m,k,ps,y,d,be=.035):return panel(n,m,k,ps,s*y,s*d,be)
 pad('Temporal fin',plate,head,[(1.88,3.15),(1.64,3.15),(1.13,2.88),(1.5,2.81),(1.83,2.87)],.38,.68)
 pad('Eye recess',dark,head,[(1.75,3.17),(2.44,2.91),(2.34,2.73),(2.07,2.62),(1.83,2.67)],.51,.793)
 pad('Ice eye',amber,head,[(1.86,3.053),(2.297,2.88),(2.244,2.765),(2.08,2.69),(1.93,2.72),(1.87,2.83)],.788,.824,.027)
 disc('Pupil',hot,head,2.087,s*.815,2.843,.113,s*.839)
 disc('Gleam',glint,head,2.12,s*.836,2.89,.047,s*.851)
 brow=bone('Brow'+('.L' if s>0 else '.R'),(1.84,s*.7,3.15),(2.41,s*.65,2.99),head)
 pad('Brow ridge',plate,brow,[(1.72,3.19),(1.8,3.29),(2.51,3.104),(2.45,2.91),(2.34,2.85),(1.9,3.04)],.39,.867,.055)
 pad('Lip ridge',plate,head,[(1.62,2.54),(1.79,2.76),(2.055,2.617),(2.45,2.72),(2.36,2.557),(2.0,2.46)],.52,.794)
 pad('Naris',dark,head,[(2.71,3.025),(2.8,3.05),(2.978,2.875),(2.892,2.837),(2.73,2.914)],.38,.507,.021)
 for lower in (0,1):
  for i,(x,y) in enumerate([(2.99,.144),(2.87,.365),(2.63,.48),(2.37,.56),(2.106,.61)]):
   if not lower and i==2:continue
   if lower:x-=.11;y-=.105
   z=2.415 if lower else 2.535;u=1 if lower else -1
   r=.092 if lower else .098
   path('Dentary' if lower else 'Fang',tooth,jaw if lower else head,[(x,s*y,z,r),(x-.013,s*y,z+.13*u,r*.78),(x-.055,s*(y-.018),z+u*(.239 if lower else  .242-i*.014),.015)],.011,8)
path('Spark',gold,head,[(2.23,0,3.13,.14),(2,0,3.365,.026)])
for o in meshes:
 for v in o.data.vertices:
  x,y,z=v.co/S
  side=1 if y>0 else -1
  if o.name.startswith(('Brow ridge','Pupil','Ice eye','Gleam','Eye recess')):
   v.co.x=S*(2.247+.79*(x-2.06)+.7*(abs(y)-.78))
   v.co.y=S*side*(.687+.76*(abs(y)-.78)-.72*(x-2.06))
   if o.name.startswith('Brow ridge'):
    v.co.z-=S*(.036+.21*(.75-abs(y)))
for s in [-1,1]:
 path('Saber',tooth,head,[(2.604,.514*s,2.634,.174),(2.68,.625*s,2.495,.178),(2.754,.684*s,2.215,.144),(2.784,.69*s,1.936,.103),(2.755,.672*s,1.674,.058),(2.692,.639*s,1.483,.015)],.013,12)
def tilt(p):
 x,y,z=p/S
 x-=1.59;z-=2.48
 return V((1.23+1.055*x-.236*z,y,3.39+.251*x+.966*z))*S
for o in meshes:
 for v in o.data.vertices:
  if o.name.startswith(('Chin','Lower gum','Dentary')):v.co.y*=.82
  if o.name.startswith(('Ice eye','Pupil','Gleam')):
   v.co.x=S*2.24+(v.co.x-S*2.24)*.733
   v.co.z=S*2.84+(v.co.z-S*2.84)*.682
   v.co.y*=1.045
  if o.name.startswith('Saber'):
   v.co.x-=max(0,2.44*S-v.co.z)*.208
  v.co=tilt(v.co)
for k in [jaw,'Brow.L','Brow.R']:
 a,c,m=bones[k];bones[k]=tilt(a),tilt(c),m
shell('Core',rock,[body]*4+[blend(body,neck,.33),neck,neck,neck],[(-1.27,1.74,.46,.48),(-.88,1.77,.723,.69),(-.38,1.842,.886,.867),(.135,1.99,.907,1.064),(.52,2.27,.795,.943),(.87,2.575,.697,.961),(1.173,2.89,.588,.806),(1.42,3.217,.444,.453)],gold)
for i,(x,z,w) in enumerate([(.618,1.604,.64),(.87,1.926,.61),(1.112,2.24,.538),(1.216,2.536,.532),(1.245,2.823,.526),(1.218,3.109,.469)]):
 profile('Gorget',gold if i<4 else boneM,body if i<2 else neck,[(x-.101,0,z-.236,.242,w*.86),(x,0,z,.347,w),(x+.081,0,z+.207,.281,w*.95)],True,be=.032)
chain=[]
tail=[(-.773,0,1.79,.634),(-1.58,0,1.57,.435),(-2.45,0,1.319,.292),(-3.097,0,1.052,.209),(-3.202,0,.651,.127),(-2.493,0,.562,.017)]
for i in range(5):chain.append(bone('Tail'+(str(i) if i else ''),tail[i][:3],tail[i+1][:3],chain[-1] if i else body))
def sweep(pts):
 p=[];w=[]
 for i,(a,c) in enumerate(zip(pts,pts[1:])):
  for t in (0,.333,.666):
   p.append(tuple(x+(y-x)*t for x,y in zip(a,c)))
   w.append(blend(chain[i-1],chain[i],.5) if not t and i else chain[i])
 p.append(pts[-1]);w.append(chain[-1])
 return p,w
p,w=sweep(tail)
p[10]=(-3.199,0,.94,.187);p[11]=(-3.24,0,.77,.157);p[13]=(-3.062,0,.54,.101);p[14]=(-2.823,0,.493,.064)
o=path('Hook',rock,w,p,.018,12);o.data.materials.append(gold)
for f in o.data.polygons:
 if f.normal.z<-.642:f.material_index=1
for s in [-1,1]:path('Tail current',stud,w,[(x,s*r*.975,z,.023 if i<11 else .009) for i,(x,y,z,r) in enumerate(p)],0,6)
fire=paint('Glacier','23DCFF',.236,.29)
nt=fire.node_tree;bs=nt.nodes['Principled BSDF'];co=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(co.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs[2],ramp.inputs[0])
r=ramp.color_ramp;r.elements[0].color=(.009,.121,.784,1);r.elements[1].color=(.081,.89,1,1);r.elements.new(.54).color=(.002,.513,1,1)
for a in ['Base Color','Emission Color']:nt.links.new(ramp.outputs[0],bs.inputs[a])
edge=paint('Ice edge','B4FCFF',.23,.42)
def ice(k,a,c,r):
 a,c=V(a),V(c);u=(c-a).normalized();v=u.cross(V((0,1,0))).normalized();d=u.cross(v)
 rows=[[a.lerp(c,t)+r*h*(v*x+d*y*.685) for x,y in ring(5,1)] for t,h in [(0,.594),(.334,1),(.701,.552),(1,.035)]]
 o=loft('Shard',rows,fire,[k]*4,.014)
 o.data.materials.append(edge)
 o.modifiers[0].material=1
 o.modifiers[0].segments=1
 o.modifiers[0].use_clamp_overlap=False
 o.modifiers[0].width=min(.012,r*.048)*S
 return o
for i,(x,z,h) in enumerate([(1.16,3.645,.702),(.725,3.237,1.233),(.185,2.801,1.357),(-.467,2.46,1.12),(-1.083,2.153,.68),(-1.609,1.895,.518),(-2.063,1.66,.427),(-2.512,1.5,.341),(-2.854,1.327,.281),(-3.102,1.129,.201)]):
 key=[neck,neck,body,body,*chain[:1],chain[1],chain[1],chain[2],chain[2],chain[3]][i]
 ice(key,(x,0,z-.149),(x-.998*h,0,z+h),.512*h)
 for s in [-1,1]:
  y=min(.47,h*.45)*s
  ice(key,(x+.04,y*.75,z-.185),(x-.67*h,y*1.49,z+.566*h),.297*h)
for s,l in [(1,'.L'),(-1,'.R')]:
 for j,(x,z) in enumerate([(2.105,4.196),(1.706,4.125),(1.393,4.006),(1.05,3.858),(.786,3.575),(.535,3.224)]):
  ice(head if j<4 else neck,(x,.505*s,z-.08),(x-.438,.817*s,z+.248),.165)
 for x in [2.158,1.729,1.338]:ice(head,(x,.109*s,4.068),(x-.42,.37*s,4.426),.184)
 hip=bone('Thigh'+l,(-.38,.697*s,1.836),(-.04,1.028*s,1.168),body)
 shin=bone('Shin'+l,(-.04,1.028*s,1.168),(-.693,1.218*s,.386),hip)
 foot=bone('Foot'+l,(-.693,1.218*s,.386),(.05,1.218*s,.138),shin)
 profile('Haunch',rock,[hip]*4+[blend(hip,shin,.353),shin,shin,shin],[(-.397,.72*s,2.228,.282,.29),(-.338,.806*s,2.016,.504,.447),(-.214,.924*s,1.624,.561,.484),(-.069,1.021*s,1.272,.44,.409),(-.171,1.089*s,1.067,.368,.319),(-.625,1.174*s,.76,.297,.286),(-.741,1.209*s,.551,.259,.24),(-.611,1.218*s,.255,.259,.301)],True,be=.049)
 path('Femoral light',stud,hip,[(.206,.862*s,2.05,.022),(.164,1.18*s,1.86,.033),(.064,1.341*s,1.659,.025),(-.03,1.407*s,1.508,.018)],0,6)
 for j in [-1,0,1]:
  ice(hip,(.039,1.356*s,1.104+j*.121),(-.173+.223*j,1.543*s,1.616+j*.123),.148)
  ice(shin,(-.59+j*.11,1.36*s,.556),(-.828+j*.121,1.432*s,.933),.105)
 profile('Heel',rock,foot,[(-.365,1.218*s,0,.532,.578),(-.356,1.218*s,.189,.557,.561),(-.461,1.218*s,.416,.414,.462),(-.586,1.218*s,.515,.224,.302)],True)
 for j in [-1,0,1]:
  x=-.088-.12*abs(j);y=1.218*s+j*.373
  profile('Toe',plate,foot,[(x,y,0,.339,.225),(x,y,.209,.349,.231),(x-.061,y,.408,.236,.184),(x-.128,y,.47,.112,.092)],True)
  profile('Talon',claw,foot,[(x+.435,y+j*.128,.011,.068,.051),(x+.318,y+j*.069,.09,.19,.151),(x+.211,y,.268,.168,.14),(x+.141,y,.344,.067,.076)],True,be=.019)
 upper=bone('UpperArm'+l,(.693,.61*s,2.504),(.479,.956*s,1.981),body)
 wrist=bone('Wrist'+l,(.479,.956*s,1.981),(1.047,1.014*s,1.897),upper)
 finger=bone('Claws'+l,(1.047,1.014*s,1.897),(1.389,1.02*s,1.493),wrist)
 path('Forelimb',plate,[upper,upper,blend(upper,wrist,.28),wrist,wrist],[(.673,.647*s,2.568,.292),(.596,.821*s,2.279,.26),(.497,.939*s,2.017,.235),(.817,.98*s,1.918,.197),(1.097,1.01*s,1.942,.147)])
 path('Current',stud,upper,[(.856,.735*s,2.697,.019),(.684,.942*s,2.529,.031),(.613,1.042*s,2.422,.032),(.598,1.069*s,2.286,.021),(.579,1.158*s,2.066,.013)],0,6)
 for j in [-1,1]:
  y=1.025*s+j*.136
  path('Knuckle',rock,finger,[(.931,y,1.945,.128),(1.158,y,1.897,.159),(1.244,y,1.824,.121)])
  path('Hook claw',claw,finger,[(1.201,y,1.839,.11),(1.31,y,1.744,.102),(1.356,y,1.578,.049),(1.322,y,1.503,.013)],.009,8)

for s,l in [(1,'.L'),(-1,'.R')]:
 path('Lightning',stud,neck,[(1.023,.649*s,3.417,.02),(.854,.703*s,3.126,.026),(.974,.69*s,2.903,.025),(.901,.735*s,2.802,.034),(.644,.852*s,2.698,.02),(.684,.942*s,2.529,.029)],.002,6)
 for x,y,z in [(1.36,.66,3.899),(1.11,.663,3.649),(.853,.652,3.384),(.59,.67,3.161)]:
  ice(head if z>3.52 else neck,(x,y*s,z),(x-.49,(y+.203)*s,z+.09),.154)
 path('Ankle glint',stud,foot if s<0 else 'Foot.L',[(-.567,1.56*s,.38,.02),(-.405,1.459*s,.438,.026),(-.341,1.218*s,.455,.031),(-.405,.972*s,.436,.022)],0,6)
 def stance(v):
  x,y,z=v/S
  v.x+=S*((.446*s+.285)*min(1,max(0,(1.9-z)/.96))+.376*max(0,min(1,(.871-z)/.45)))
  v.y+=s*.113*S*min(1,max(0,(1.9-z)/.9))
 for n in ['Thigh','Shin','Foot']:
  a,c,_=bones[n+l];stance(a);stance(c)
 for o in meshes:
  if o.vertex_groups[0].name in ('Thigh'+l,'Shin'+l,'Foot'+l):
   for v in o.data.vertices:stance(v.co)
for o in meshes:
 if o.name.startswith('Talon'):
  for v in o.data.vertices:
   v.co.z*=1.205
   v.co.x+=.034*S
 if o.name.startswith('Shard'):
  for v in o.data.vertices:
   if v.co.z/S>3.45 and o.vertex_groups[0].name=='Head':
    v.co.z-=.081*S
arm=b.data.armatures.new('Cryorex locomotion');rig=b.data.objects.new('Cryorex',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['parents']='Icefang x Blaze Rex';rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*.906'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,gape,nod in [(1,'Rest',0,0),(12,'Brace',.12,9),(25,'Pounce',.68,-4),(34,'Roar',1,0),(42,'Recoil',.22,-9),(51,'Greet',.09,-7),(61,'Settle',0,0),(71,'Step',0,1),(81,'Pass',0,0),(91,'Step B',0,1),(101,'Pass B',0,0),(111,'Watch',0,-2),(121,'Rest',0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=gape;rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,nod*.63+3 if f==25 else nod*.63,f);rot(neck,nod*.37,f)
 for i,k in enumerate(chain):rot(k,5*sin((f-1)*pi/30+i*.32)*sin((f-1)*pi/120),f,(0,0,1))
 for s,l in [(1,'.L'),(-1,'.R')]:
  swing=s*(1 if f==71 else -1 if f==91 else 0)
  rot('Brow'+l,-10 if f==51 else gape*3,f)
  for tag,a in zip(('Thigh','Shin','Foot','UpperArm','Wrist','Claws'),(14*swing,-24*swing,10*swing,-16*swing-5*gape,12*gape,-8*gape)):rot(tag+l,a,f)
for curve in rig.animation_data.action.fcurves:
 for key in curve.keyframe_points:key.interpolation='LINEAR'
sc.frame_set(1)
graph=b.context.evaluated_depsgraph_get()
feet=[o for o in meshes if o.name.startswith(('Heel','Toe','Talon'))]
heights=[]
for f in range(1,122):
 sc.frame_set(f)
 z=min(v.co.z for o in feet for v in o.evaluated_get(graph).data.vertices)
 heights.append(z)
for f,z in enumerate(heights,1):
 pb[root].location=arm.bones[root].matrix_local.to_3x3().inverted()@V((0,0,-z))
 pb[root].keyframe_insert('location',frame=f)
print('bones',len(bones),flush=True)
sc.frame_set(1)
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.81,.86,1.05);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=False;floor.location.z=-.002
paper=paint('Sweep','F3F7FF',.3,.15);floor.data.materials.append(paper);floor.is_shadow_catcher=True
for loc,power,size,color in [((4,5,10),1250,5,(1,.86,.78)),((-6,-4,7),450,5,(.83,.82,1)),((8,3,4),430,5,(1,.87,.76)),((-3,-4,10),1420,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.18
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 floor.hide_render=False
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (720,540)
  sc.cycles.samples=5 if n=='Reference' else 2
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(18,-25,1);center=(-.25,0,2.176)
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
sc.frame_set(1);view(hero,7.8,center)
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

assert max(abs(min(v.co.z for ob in human.objects for v in ob.data.vertices)),abs(max(v.co.z for ob in human.objects for v in ob.data.vertices)-1.8))<.0001
assert len(bones)==24 and max(abs(v) for v in heights)<.14
print('CONTACT',min(heights),max(heights),flush=True)
b.ops.wm.save_as_mainfile(filepath=str(out/'Cryorex.blend'))

render('Reference',34,hero,7.3,center)
if '--quick' in sys.argv:
 render('Closed',1,(18,-23,1),3.37,(1.94,0,3.53),(400,300))
 render('Front',34,(24,0,2),6.7,(0,0,2.1),(400,300))
 sys.exit()
for name,f,v,w,t in [('Neutral',1,hero,7.7,center),('Front',34,(25,0,1),6.59,(0,0,2.112)),('Side',34,(0,-25,1),8.2,center),('Rear',1,(-25,0,1),6.59,(0,0,2.112)),('Face',1,(19,-22,2),3.88,(1.86,0,3.54)),('Open',34,(17,-24,1),3.99,(1.8,0,3.42)),('Combat',12,(19,-19,2),7.36,center),('Icon',34,hero,7.3,center),('Top',1,(0,-.001,28),8.9,center),('QuarterRear',1,(-19,-22,5),8.6,center),('Stride',71,hero,7.7,center),('Scale',1,(0,-24,1),11.8,(-1.2,0,2.77))]:
 if name=='Scale':human.hide_viewport=False;human.hide_render=False
 render(name,f,v,w,t,(144,108) if name=='Icon' else (600,450))
