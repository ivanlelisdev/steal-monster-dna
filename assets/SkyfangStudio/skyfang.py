import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.53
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
  noise=add('ShaderNodeTexNoise');noise.location=(-590,0);noise.inputs['Scale'].default_value=98;noise.inputs['Detail'].default_value=3;l(a.outputs[0],noise.inputs[0])
  bump=add('ShaderNodeBump');bump.location=(-230,-160);bump.inputs['Strength'].default_value=.175;bump.inputs['Distance'].default_value=.005 if r>.5 else .0018
  l(noise.outputs[0],bump.inputs['Height']);l(bump.outputs[0],p.inputs['Normal'])
  mix=add('ShaderNodeValToRGB');mix.location=(-325,390)
  for i,f in enumerate([.68,1.24]):mix.color_ramp.elements[i].color=tuple(c*f for c in col[:3])+(1,)
  l(noise.outputs[0],mix.inputs[0]);l(mix.outputs[0],p.inputs['Base Color'])
  rng=add('ShaderNodeMapRange');rng.location=(-300,110);rng.inputs[3].default_value=r-.14;rng.inputs[4].default_value=r+.14;l(noise.outputs[0],rng.inputs[0]);l(rng.outputs[0],p.inputs['Roughness'])
 return m
white=paint('Snow guard hair','F4F6FF');frost=paint('Silver pelt','C1D2EE');blue=paint('Winter blue','386DAF');slate=paint('Undercoat','5575A1');ice=paint('Glacial glass','26B6FA',.35);rim=paint('Frozen edges','82E5FF',.33);deep=paint('Cobalt quills','397FCC',.42)
black=paint('Eye sockets','101425',.24);nose=paint('Charcoal nose','202237',.53);cyan=paint('Arctic iris','00D4FF',.2,.45);glint=paint('Catchlight','FFFFFF',.14,1)
dark=paint('Throat','2F0E1B',.48);gum=paint('Gingiva','863347',.44);pink=paint('Tongue','E4616A',.39);ivory=paint('Enamel','FFF6DC',.34)
bones={};meshes=[]
def bone(n,a,c,parent=None):bones[n]=(V(a)*S,V(c)*S,parent);return n
root=bone('Root',(0,0,0),(0,0,.6))
hip=bone('Pelvis',(-2,0,2.91),(-1.13,0,3),root)
sp=bone('Spine',(-1.13,0,3),(.1,0,3.01),hip)
ch=bone('Chest',(.1,0,3.01),(.85,0,3.22),sp)
neck=bone('Neck',(.85,0,3.22),(1.81,0,4.24),ch)
head=bone('Head',(1.81,0,4.24),(3.85,0,4),neck)
jaw=bone('Jaw',(2.62,0,3.86),(3.8,0,3.51),head)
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
def blade(n,m,w,start,end,r,d,curve=.07):
 a=V(start);v=V(end)-a;u=V((-v.z,0,v.x)).normalized()
 if u.z<0:u=-u
 y=v.normalized().cross(u).normalized()
 return loft(n,[[a+t*v+u*(r*scale*i+curve*sin(pi*t))+y*d*j*scale for i,j in [(-1,0),(-.77,.54),(.02,1),(.84,.52),(1,0),(.73,-.57),(-.18,-1),(-.83,-.46)]] for t,scale in [(0,.43),(.31,1),(.62,.78),(.97,.11),(1,.044)]],m,[w]*5,.024)
profile('Thorax',blue,[hip,hip,blend(hip,sp,.37),sp,blend(sp,ch,.58),ch,ch,ch],[(-2.89,0,2.96,.35,.47),(-2.41,0,2.95,.83,.82),(-1.8,0,2.96,.84,.87),(-1.03,0,3.1,.7,.76),(-.14,0,3.02,.82,.95),(.59,0,3.01,1.06,1.15),(1.16,0,3.21,.83,.96),(1.63,0,3.45,.52,.62)])
profile('Neck ruff',frost,[ch,blend(ch,neck,.62),neck,neck],[(.44,0,3.2,.72,.75),(1,0,3.57,.94,1.01),(1.68,0,4,.91,.87),(2.28,0,4.14,.69,.78)])
ts=[(-2.38,0,3.22),(-3.42,0,3.15),(-4.47,0,2.37),(-5.64,0,1.95)]
t1,t2,t3=[bone('Tail.%d'%i,ts[i],ts[i+1],hip if i==0 else 'Tail.%d'%(i-1)) for i in range(3)]
profile('Brush',deep,[t1,t1,blend(t1,t2,.45),t2,blend(t2,t3,.53),t3,t3],[(-2.42,0,3.24,.31,.3),(-3,0,3.33,.44,.45),(-3.58,0,3.11,.54,.54),(-4.16,0,2.62,.52,.61),(-4.68,0,2.23,.49,.51),(-5.38,0,1.97,.29,.27),(-5.95,0,1.88,.03,.025)])
for k in [-1,1]:
 for i,(x,z,u,v) in enumerate([(-2.59,3.54,-4.12,3.77),(-3.26,3.49,-4.92,3.34),(-3.97,3.04,-5.4,2.56),(-4.25,2.65,-6.344,1.53),(-4.07,2.48,-5.81,1.079),(-3.44,2.68,-5.027,1.39)]):
  blade('Ice brush',[ice,deep,ice,ice,frost,deep][i],[t1,t2,t2,t3,t3,t2][i],(x,k*.24,z),(u,k*.42,v),.33,.24,.11 if i<3 else -.12)

for k,side in [(-1,'.R'),(1,'.L')]:
 for front in [True,False]:
  y=(1.022 if front else .855)*k
  n='Front' if front else 'Back'
  a,c,d,f=[(x,y,z) for x,z in ([(.76,3.26),(.42,2.06),(.93,.54),(1.49,.24)] if front else [(-2.15,3.17),(-1.83,2.06),(-2.67,1.14),(-2.54,.48)])]
  up=bone(n+'Upper'+side,a,c,ch if front else hip);lo=bone(n+'Lower'+side,c,d,up)
  if not front:heel=bone('Hock'+side,d,f,lo)
  x=.98 if front else -2.5
  paw=bone(n+'Paw'+side,d if front else f,(x+.54,y,.18),lo if front else heel)
  if front:
   seq=[(.74,3.83,.32,.29),(.77,3.36,.56,.48),(.72,2.98,.56,.493),(.51,2.37,.57,.487),(.42,2.08,.469,.423),(.55,1.86,.453,.4),(.71,1.53,.438,.386),(.87,.88,.354,.338),(.94,.58,.32,.31),(1,.32,.27,.26)]
   weights=[up]*3+[blend(up,lo,.12),blend(up,lo,.46),blend(up,lo,.84),lo,lo,blend(lo,paw,.35),paw]
  else:
   seq=[(-2.21,3.59,.33,.31),(-2.24,3.22,.67,.48),(-2.13,2.86,.76,.55),(-1.95,2.35,.63,.49),(-1.9,2.09,.52,.42),(-2.02,1.89,.52,.36),(-2.39,1.61,.38,.31),(-2.66,1.26,.32,.28),(-2.69,1.11,.273,.26),(-2.61,.91,.24,.232),(-2.54,.52,.244,.24),(-2.51,.32,.26,.25)]
   weights=[up]*3+[blend(up,lo,.13),blend(up,lo,.47),blend(up,lo,.78),lo,blend(lo,heel,.21),blend(lo,heel,.5),heel,blend(heel,paw,.38),paw]
  o=profile(n+' limb'+side,white,weights,[(u,y,z,r,h) for u,z,r,h in seq],True,be=.05)
  o.data.materials.append(blue)
  for p in o.data.polygons:
   if (p.center.z/S>2.31 if front else p.center.z/S<1.91):p.material_index=1
  profile('Metacarpal'+side,blue,paw,[(x,y,.008,.349,.33),(x,y,.23,.37,.34),(x-.03,y,.51,.284,.279),(x-.034,y,.598,.17,.19)],True)
  for i in [-1,0,1]:
   t=y+i*.307;q=x+.306-.075*abs(i)
   profile('Digit'+side,frost,paw,[(q,t,0,.37,.16),(q,t,.17,.37,.159),(q-.065,t,.4,.345,.156),(q-.13,t,.517,.232,.134)],True,ring(8,.74),.04)
   profile('Ice claw'+side,deep,paw,[(q+.164,t,.247,.251,.192),(q+.327,t,.241,.209,.162),(q+.495,t,.076,.073,.142)],be=.01)
  if not front:
   def panel(name,mat,x,z,offset,r,h):
    return loft(name,[[(x+r*i*g+.28*h*j*g,k*(offset+l),z+h*j*g) for i,j in ring(8,.42)] for l,g in [(0,.87),(.032,1),(.075,.82)]],mat,[up]*3,.03)
for k in [-1,1]:
 for m,x,y,z,u,v,h,r,d in [
 (ice,1.63,.38,4.59,.08,.78,5.06,.4,.32),(deep,1.44,.44,4.22,-.43,.79,4.24,.45,.35),
 (ice,1.25,.68,3.96,-.16,1.04,3.14,.41,.27),(blue,1.14,.4,3.99,-.87,.53,3.68,.34,.22),
 (white,2.22,.72,4.27,.66,1.18,4.42,.38,.29),(white,2.38,.65,4.07,1.09,1.08,3.12,.378,.287),
 (white,2.27,.44,3.94,1.56,.74,2.69,.366,.26),(frost,2.26,.3,3.86,1.74,.42,2.39,.345,.25)]:
  blade('Mane',m,head if m==white else neck,(x,k*y,z),(u,k*v,h),r,d)
blade('Bib',white,neck,(2.23,0,3.96),(1.92,0,2.6),.36,.46)
profile('Cranium',white,head,[(1.39,0,4.31,.51,.62),(1.77,0,4.37,.888,.893),(2.35,0,4.38,.995,.94),(2.73,0,4.35,.895,.8),(3.12,0,4.32,.637,.56),(3.33,0,4.28,.459,.355)])
for k in [-1,1]:
 ear=bone('Ear'+str(k),(1.94,k*.58,4.79),(1.35,k*.92,5.84),head)
 blade('Pinna',white,ear,(2.22,k*.51,4.66),(1.17,k*.96,5.89),.462,.283)
 blade('Ear inset',slate,ear,(1.84,k*.87,4.988),(1.33,k*1.02,5.719),.214,.103)
 blade('Crown',white,head,(2.68,k*.31,5.01),(1.691,k*.463,5.979),.299,.199)
 # facial planes follow the sloped outer wall of the orbit
 def face(n,m,x,z,r,h,off,depth,shape=ring(20,1)):
  return loft(n,[[(x+i*r*f,k*(.774-.68*(x+i*r*f-2.83)+off+dep),z+j*h*f) for i,j in shape] for dep,f in [(-.29 if n in ("Orbit","Brow ridge") else -.087,.78),(0,1),(depth,.88)]],m,[head]*3,.017)
 face('Orbit',black,2.807,4.45,.438,.342,.052,.038,[(-1,1),(-.46,.88),(.65,.097),(1,-.026),(.75,-.52),(.39,-.85),(-.1,-.94),(-.63,-.65),(-.91,-.07)])
 face('Iris',cyan,2.829,4.413,.222,.212,.092,.035)
 face('Pupil',black,2.915,4.478,.139,.159,.138,.02)
 face('Eye sheen',glint,2.856,4.539,.048,.056,.165,.014)
 face('Brow ridge',frost,2.79,4.74,.52,.347,.106,.09,[(-1,.86),(-.58,.96),(.61,-.009),(1,-.62),(.83,-.84),(.12,-.35),(-.72,.264)])
profile('Nasal bridge',white,head,[(2.72,0,4.225,.713,.406),(3.01,0,4.19,.648,.375),(3.44,0,4.035,.547,.333),(3.847,0,3.951,.408,.327),(3.99,0,3.95,.326,.232)],shape=ring(12,.61))
profile('Nose leather',nose,head,[(3.81,0,4.042,.293,.172),(3.986,0,4.023,.364,.216),(4.138,0,4.056,.28,.137)],shape=[(-1,.74),(-.73,1),(.73,1),(1,.74),(.87,0),(.34,-.93),(0,-1),(-.34,-.93),(-.87,0)])
def mouth(n,m,w,data):profile(n,m,w,[(x,0,z,r,h) for x,z,r,h in data],shape=ring(12,.59),be=.022)
mouth('Mouth cavity',dark,head,[(2.61,3.87,.605,.195),(2.98,3.828,.585,.102),(3.54,3.696,.451,.059),(3.89,3.673,.273,.038)])
mouth('Lower jaw',white,jaw,[(2.43,3.735,.65,.25),(2.79,3.714,.642,.22),(3.14,3.573,.577,.184),(3.641,3.448,.415,.137),(3.831,3.488,.285,.107)])
mouth('Gums',gum,jaw,[(2.64,3.83,.54,.127),(3.15,3.682,.506,.064),(3.75,3.562,.288,.052)])
profile('Oral lining',dark,[head,blend(head,jaw,.6),jaw],[(2.94,0,3.854,.212,.499),(2.992,0,3.8,.195,.493),(3.021,0,3.746,.163,.465)],True,be=.01)
mouth('Tongue',pink,jaw,[(2.755,3.84,.351,.111),(3.18,3.725,.327,.119),(3.565,3.621,.248,.064),(3.64,3.595,.123,.032)])
for k in [-1,1]:
 for i,(x,y,z,h) in enumerate([(3.51,.439,3.722,-.202),(3.72,.34,3.707,-.129),(3.24,.392,3.668,.121),(3.56,.267,3.58,.132)]):
  profile('Canine',ivory,head if i<2 else jaw,[(x,k*y,z,.074,.052),(x,k*y,z+h*.42,.06,.042),(x-.036,k*y,z+h,.006,.006)],True,be=.009)

indigo=paint('Ultramarine','244CB9',.43)
ink=paint('Midnight vanes','152965')
red=paint('Scarlet vane','E62D52')
royal=paint('Cobalt ridge','386AE7',.41)
lilac=paint('Moon silver','E2E5FA',.4)
for k,side in [(-1,'.R'),(1,'.L')]:
 arm=bone('Wing'+side,(-.59,k*.45,3.58),(-.31,k*1.85,4.52),ch)
 wrist=bone('Wrist'+side,(-.31,k*1.85,4.52),(.29,k*3.04,6.34),arm)
 tip=bone('Fan'+side,(.29,k*3.04,6.34),(-1.65,k*7.7,8.12),wrist)
 def spar(name,m,w,seq):
  return loft(name+side,[[(x+r*a,k*y,z+h*b1) for a,b1 in ring(8,.58)] for x,y,z,r,h in seq],m,w if type(w)==list else [w]*len(seq),.048)
 spar('Scapular',ink,[arm,arm,arm,blend(arm,wrist,.5),wrist,wrist,wrist],[(-.61,.35,3.5,.465,.52),(-.58,.9,3.72,.442,.465),(-.375,1.56,4.126,.36,.424),(-.31,1.85,4.52,.345,.451),(-.07,2.265,5.16,.32,.596),(.22,2.855,6.023,.327,.42),(.29,3.201,6.34,.216,.272)])
 spar('Carpal rail',indigo,[arm,arm,blend(arm,wrist,.5),wrist,wrist],[(-.265,.663,3.789,.14,.174),(-.145,1.38,4.145,.138,.231),(.009,1.824,4.533,.146,.352),(.474,2.84,6.101,.145,.38),(.45,3,6.27,.093,.192)])
 spar('Cuff',royal,wrist,[(.283,2.57,6.061,.188,.199),(.312,2.891,6.34,.429,.454),(.224,3.266,6.536,.377,.368),(-.104,3.89,6.735,.196,.251),(-.38,4.28,6.953,.018,.03)])
 spar('Enamel',rim,wrist,[(.655,2.89,6.38,.053,.09),(.669,2.955,6.437,.085,.157),(.549,3.246,6.572,.089,.157),(.514,3.274,6.581,.047,.089)])
 def plume(n,m,w,a,c,r,bow,thick):
  a=V(a);v=V(c)-a;u=V((0,-v.z,v.y)).normalized()
  shape=[(-1,0),(-.76 , .62),(.04,1),(.84,.48),(1,0),(.76,-.58),(-.24,-.84),(-.86,-.4)]
  rings=[]
  for t,g in [(0,.41),(.26,.93),(.58,1),(.801,.755),(.938,.343),(1,.028)]:
   row=[]
   for j,d in shape:
    x,y,z=a+v*t+u*(r*j*g-bow*sin(pi*t))+V((thick*d*g,0,0))
    row.append((x,k*y,z))
   rings.append(row)
  loft(n+side,rings,m,[w]*6,.027)
 # Each row grows from the same bent leading edge.
 prim=[(2.96,6.19,8.17,8.24),(2.82,5.974,8.34,6.974),(2.59,5.68,7.83,5.73),(2.28,5.25,6.977,4.92),(2.02,4.89,6.04,4.25),(1.79,4.491,4.986,3.831),(1.35,4.071,4.06,3.48),(1.02,3.813,3.177,3.229)]
 for i,(y,z,v,h) in enumerate(prim):
  parent=tip if i<4 else wrist if i<6 else arm
  x=.025-.088*i
  plume('Snow primary %02d'%i,white if i%2==0 else lilac,parent,(x-.213,y,z),(-1.267-i*.055,v,h),.415-i*.013,.365-.044*i,.143)
  if i==7:continue
  plume('Sapphire secondary %02d'%i,royal if i==0 else indigo,parent,(x-.026,y,z),(-.676-i*.036,v-(1.6 if i<4 else .74),h+(.21 if i<4 else .22)),.351-i*.008,.119,.139)
  plume('Cardinal covert %02d'%i,red,parent,(x+.141,y-.14,z-.084),(-.216-i*.042,y+(v-y)*.454,h*.46+z*.54-.032),.239,.072,.118)
 # shoulder mantle and raised square
 def armor(n,m,x,z,off,w,h):
  return loft(n+side,[[(x+w*a*g+.36*h*b1*g,k*(off+l-.104*a*a),z+h*b1*g) for a,b1 in ring(8,.45)] for l,g in [(0,.77),(.144,1),(.269,.907)]],m,[ch]*3,.054)
 armor('Pauldron',lilac,.603,3.249,1.369,.92,.618)
 armor('Plate stud',white,.607,3.329,1.589,.294,.219)
 blade('Scapular plume',white,ch,(.806,k*1.265,3.49),(-.579,k*1.476,2.618),.396,.219)
 blade('Neck crest',ice,neck,(1.44,k*.451,4.583),(.118,k*.745,5.728),.395,.235)
 blade('Brow blade',deep,head,(3.112,k*.775,4.572),(1.85,k*1.184,5.232),.179,.162)
 blade('Chest feather',frost,neck,(1.85,k*.64,3.626),(1.047,k*1.008,2.293),.417,.294)


# UV islands for texture painting, procedural materials use local coordinates
b.ops.object.select_all(action='DESELECT')
for obj in meshes:obj.select_set(True)
b.context.view_layer.objects.active=meshes[0]
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT')
b.ops.uv.smart_project(angle_limit=1.12,island_margin=.002)
b.ops.object.mode_set(mode='OBJECT')
b.ops.object.select_all(action='DESELECT')
arm=b.data.armatures.new('Skyfang');rig=b.data.objects.new('Skyfang',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT');arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Skyfang rig','ARMATURE').object=rig
rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.,description='Rest to snarl')
pb=rig.pose.bones

# Convert horizontal jaw hinge to local bone coordinates.
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.75-0.103'
sc.render.fps=30;sc.frame_end=61
rig['species']=38
rig.animation_data_create()
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,q,gape,flex in [(1,'Rest',0,0.,-14),(13,'Brace',.55,.12,-7),(25,'Skyfang',1,.91,0),(36,'Roar',.82,1.,9),(48,'Gather',.39,.29,-18),(61,'Rest',0,0.,-14)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=gape;rig.keyframe_insert('["Jaw Open"]',frame=f)
 pb[root].location=(0,-.57*S*q,0);pb[root].keyframe_insert('location',frame=f)
 rot(neck,q*12,f);rot(head,q*-3,f);rot(ch,q*4,f);rot(t1,-q*4,f);rot(t2,q*7,f)
 for side,k in [('.R',-1),('.L',1)]:
  rot('Wing'+side,k*flex,f,(1,0,0));rot('Wrist'+side,-k*flex*.41,f,(1,0,0));rot('Fan'+side,k*flex*.31,f,(1,0,0))
  for n,a in [('FrontUpper',8),('FrontLower',-58),('FrontPaw',46),('BackUpper',-8),('BackLower',33),('Hock',-19),('BackPaw',-6)]:rot(n+side,a*q,f)
rig.animation_data.action.name='Skyfang | Brace and roar'
corrections=[]
for f in range(1,62):
 sc.frame_set(f);graph=b.context.evaluated_depsgraph_get()
 for name in ['Front.R','Front.L','Back.R','Back.L']:
  p=pb[name[:-2]+'Upper'+name[-2:]]
  z=min(v.co.z for o in meshes if o.name.startswith('Digit') and o.vertex_groups.get(name[:-2]+'Paw'+name[-2:]) for v in o.evaluated_get(graph).data.vertices)
  transform=p.parent.matrix.to_3x3()@p.parent.bone.matrix_local.to_3x3().inverted()@p.bone.matrix_local.to_3x3()
  corrections.append((p,f,transform.inverted()@V((0,0,-z))))
for p,f,loc in corrections:
 p.location=loc;p.keyframe_insert('location',frame=f)
sc.frame_set(1)

def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Frost');sc.world.color=(.318,.35,.47)
b.ops.mesh.primitive_plane_add(size=800);floor=b.context.object;floor.name='Studio sweep'
paper=paint('Backdrop','FAFBFF',.3,1.23);floor.data.materials.append(paper)
nt=paper.node_tree;ao=nt.nodes.new('ShaderNodeAmbientOcclusion');ao.inputs['Distance'].default_value=1.65;ao.samples=6
ao.inputs['Color'].default_value=(.93,.953,1,1)
for key in ['Base Color','Emission Color']:nt.links.new(ao.outputs['Color'],nt.nodes['Principled BSDF'].inputs[key])

for loc,power,size,color in [((5,-5,11),780,5,(1,.91,.86)),((-6,-5,6),420,5,(.76,.85,1)),((-3,4,9),1050,4,(.76,.89,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,2))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.clip_end=1000;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=4;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.08
def view(pos,w,target=(-.91,0,2.94)):
 cam.location=V(target)*S+V(pos)*S*6;aim(cam,target);cam.data.ortho_scale=w*S
view((24,-30,1.12),14,(-1.14,0,3.89))
sc.render.resolution_percentage=100;sc.render.resolution_x=690;sc.render.resolution_y=474
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
b.ops.object.select_all(action='DESELECT');rig.select_set(True);b.context.view_layer.objects.active=rig
b.context.preferences.filepaths.save_version=0
# Optional human scale comparison
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(-6.85+x/S,-.75+y/S,z/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True
rig['Species']='Skyfang'
sc.render.resolution_x=720;sc.render.resolution_y=540;sc.cycles.samples=5
b.ops.wm.save_as_mainfile(filepath=str(out/'Skyfang.blend'))
if '--scene-only' in sys.argv:sys.exit(0)
def render(n,f,pos,w,t=(-.91,0,2.94)):
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)
hero=(24,-30,1.12)
sc.render.resolution_x=1120;sc.render.resolution_y=840;sc.cycles.samples=10
render('Reference',25,hero,13.14,(-.754,0,3.87))
sc.render.resolution_x=160;sc.render.resolution_y=120
render('Icon',25,hero,13.14,(-.754,0,3.87))
sc.render.resolution_x=720;sc.render.resolution_y=540;sc.cycles.samples=6
render('Front',1,(35,0,2),20,(0,0,3.69))
render('Face',36,hero,5.58,(2.58,0,3.55))
if '--test' in sys.argv:sys.exit(0)
render('Rest',1,hero,14,(-1.21,0,3.71))
render('Closed',1,hero,5.65,(2.5,0,4.26))
render('Side',1,(0,-32,2),11.7,(-.93,0,3.68))
render('Rear',1,(-35,-2,2),20,(0,0,3.69))
human.hide_render=False;human.hide_viewport=False
render('Scale',1,(8,-32,2),13.6,(-1.46,0,3.68))
