import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.165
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
  for i,f in enumerate([.81,1.13]):mix.color_ramp.elements[i].color=tuple(c*f for c in col[:3])+(1,)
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

ruby=paint('Carmine scales','BC3040',.51)
red=paint('Vermilion','EF493F',.45)
wine=paint('Oxblood','77223A',.54)
plum=paint('Dark garnet','532238',.57)
horn=paint('Basalt','392336',.42)
gold=paint('Honey','FFB551',.48,.08)
cream=paint('Sand','FFDA85',.49)
ember=paint('Fire','FF7306',.47,.97)
ink=paint('Lashes','210D20',.37)
iris=paint('Sulphur','FFE574',.27,.27)
white=paint('Glint','FFFFFF',.19,1)
ivory=paint('Fang','FFF1CE',.39)
gums=paint('Gums','A92A35',.48)
inside=paint('Palate','470C1B',.57)
rose=paint('Tongue','FF5658',.4)
root=bone('Root',(0,0,0),(0,0,1))
sp=bone('Spine',(-1.22,0,1.45),(.67,0,2.13),root)
neck=bone('Neck',(.67,0,2.13),(1.33,0,3.83),sp)
head=bone('Head',(1.33,0,3.83),(2.88,0,4.28),neck)
jaw=bone('Jaw',(1.77,0,3.98),(3,0,4.26),head)
t1=bone('Tail.1',(-1.3,0,1.55),(-2.74,0,1),sp)
t2=bone('Tail.2',(-2.74,0,1),(-4.28,0,1.35),t1)
t3=bone('Tail.3',(-4.28,0,1.35),(-5.86,0,.48),t2)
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
def vent(o,N,k):
 o.data.materials.append(gold)
 for p in o.data.polygons:
  if p.index>=2 and abs((p.index-2)%N-(3*N/4-1))<=k:p.material_index=1
vent(profile('Mantle',wine,sp,[(x,0,z,w,h) for x,z,w,h in [(-1.99,1.39,.38,.4),(-1.52,1.44,.665,.624),(-1.03,1.53,.755,.706),(-.55,1.59,.723,.736),(.03,1.75,.81,.855),(.56,1.93,.888,.92),(.88,2.08,.76,.835),(1.19,2.24,.55,.659),(1.41,2.39,.23,.33)]],shape=ring(16)),16,2)
profile('Nape',wine,[sp,blend(sp,neck,.35),neck,neck,neck,blend(neck,head,.32),head],[(x,0,z,w,h) for x,z,w,h in [(.48,1.83,.75,.77),(.77,2.27,.782,.741),(1.02,2.64,.631,.621),(1.16,3.04,.507,.516),(1.29,3.56,.43,.479),(1.407,3.89,.439,.506),(1.55,4.18,.395,.467)]],True)
for i,(x,z,w,h) in enumerate([(.42,1.41,.615,.74),(.886,1.78,.606,.601),(1.159,2.266,.59,.498),(1.32,2.79,.492,.377),(1.465,3.28,.434,.316),(1.562,3.699,.379,.315)]):
 profile('Gorget %02d'%i,gold if i<3 else cream,sp if i<2 else neck,[(x+t*h,0,z+d,w*r,h*r) for t,d,r in [(-.48,-.389,.88),(-.21,-.235,1),(0,.128,.98),(.142,.321,.927)]],True,ring(8,.74))
seq=[(-1.41,1.49,.485),(-1.91,1.268,.462),(-2.42,1.055,.37),(-2.98,1,.302),(-3.51,1.085,.268),(-4.07,1.332,.231),(-4.456,1.406,.199),(-4.95,1.314,.164),(-5.314,1.108,.128),(-5.73,.742,.079),(-5.99,.427,.019)]
vent(profile('Ember whip',ruby,[sp,blend(sp,t1,.75),t1,blend(t1,t2,.62),t2,blend(t2,t3,.21)]+[t3]*5,[(x,0,z,w,w) for x,z,w in seq]),12,1)
for i,(x,z,w,k) in enumerate([(-1.94,1.57,.31,t1),(-2.95,1.251,.216,t2),(-3.95,1.485,.181,t2),(-4.89,1.412,.137,t3),(.696,3.179,.207,neck),(.884,3.639,.218,neck)]):
 path('Crest spur',wine,k,[(x,0,z,w),(x-w*.61,0,z+w*.68,w*.8),(x-w*1.6,0,z+w*1.17,.018)])
profile('Cranium',ruby,head,[(x,0,z,w,h) for x,z,w,h in [(.875,4.04,.21,.34),(1.169,4.126,.525,.605),(1.65,4.219,.679,.689),(2.04,4.29,.608,.577),(2.361,4.375,.397,.365)]],shape=ring(16,.8))
def lip(x):return 3.975+.25*(x-1.77)
for upper in [True,False]:
 k=head if upper else jaw
 sign=1 if upper else -1
 seq=[(1.72,.606,.596),(2.03,.586,.54),(2.383,.487,.434),(2.671,.421,.477),(2.94,.364,.412),(3.064,.256,.298),(3.102,.124,.133)] if upper else [(1.577,.472,.391),(1.868,.524,.412),(2.227,.443,.311),(2.582,.375,.261),(2.87,.303,.233),(3,.159,.15)]
 loft('Maxilla' if upper else 'Mandible',[[(x,w*y,lip(x)+sign*(h*z+.006)) for y,z in [(-1,.19),(-.94,.64),(-.65,.94),(0,1),(.65,.94),(.94,.64),(1,.19),(.9,0),(.61,.102),(0,.186),(-.61,.102),(-.9,0)]] for x,w,h in seq],red if upper else gold,[k]*len(seq),.032)
 for m,a,d in [(gums,.94,.062),(inside,.825,.012)]:
  profile('Gum line' if a>.9 else 'Oral lining',m,k,[(x,0,lip(x)+sign*d,w*a,.059) for x,w,h in seq[:-1]],be=.012)
 for j in [-1,1]:
  for i,(x,y) in enumerate([(2.077,.499),(2.344,.43),(2.607,.369),(2.853,.314),(2.995,.143)] if upper else [(2.149,.333),(2.392,.29),(2.683,.241),(2.829,.11)]):
   size=(.253 if i==3 else .191) if upper else .169
   profile('Canine',ivory,k,[(x-.062*t,j*(y+.025*t),lip(x)+sign*(.055-size*t),r*.114,r*.073) for t,r in [(0,.84),(.196,1),(.698,.474),(1,.043)]],True,ring(8),.008)
profile('Tongue',rose,jaw,[(x,0,lip(x)+h,w,d) for x,w,h,d in [(1.902,.239,0,.06),(2.212,.304,.033,.105),(2.569,.208,.046,.102),(2.755,.124,.024,.034)]])
profile('Gullet',inside,[jaw,blend(jaw,head,.26),blend(jaw,head,.74),head],[(2.102,0,z,.235,w) for z,w in [(3.85,.36),(3.985,.428),(4.103,.426),(4.231,.324)]],True)
for side in (-1,1):
 suffix='.L' if side>0 else '.R'
 def pane(n,m,key,x,y,z,w,h,depth,tilt=0,slope=0,shape=ring(12,.9)):
  rows=[]
  for r,d in [(1,0),(.99,.45),(.83,.84),(.55,1),(.2,1.03)]:
   rows.append([(x+w*u*r,side*(y+d*depth+slope*w*u*r),z+(h*v+tilt*w*u)*r) for u,v in shape])
  return loft(n+suffix,rows,m,[key]*5,.012)
 socket=[(-1,.65),(-.79,-.36),(-.48,-.85),(-.05,-1),(.47,-.81),(.82,-.29),(1,.44),(.52,.56),(-.39,.72)]
 pane('Socket',ink,head,1.947,.535,4.367,.398,.238,.141,.045,-.187,socket)
 for n,m,x,y,z,w,h,d in [('Amber',iris,1.989,.662,4.361,.155,.151,.034),('Slit',ink,2.026,.681,4.37,.071,.121,.035),('Spark',white,2.041,.712,4.42,.041,.048,.015)]:
  pane(n,m,head,x,y,z,w,h,d,0,-.187,ring(16,1))
 pane('Brow',ruby,head,1.891,.484,4.574,.53,.145,.241,-.085,-.151,[(-1,-.14),(-.59,-.66),(.869,-.63),(1,.345),(.23,1),(-.71,.62)])
 pane('Nostril',wine,head,2.798,.329,4.575,.123,.055,.091,-.391,-.122)
 pane('Hinge scale',gold,jaw,1.891,.446,3.843,.315,.24,.101,-.189,.01)
 for i,(a,c,d,m) in enumerate([(1.592,1.083,.273,red),(1.121,.612,.256,horn),(.661,-.107,.215,ruby)]):
  path('Crown horn',m,head,[(a,.444*side,4.367,d),((a+c)/2,.457*side,4.386,d*.94),(c,.467*side,4.436,d*.885 if i<2 else .021)])
 path('Raked cheek',wine,head,[(1.374,.32*side,4.02,.225),(.964,.465*side,3.868,.174),(.481,.51*side,3.797,.023)])
 path('Flame diadem',red,head,[(1.893,.239*side,4.761,.144),(1.461,.268*side,4.871,.133),(1.029,.311*side,5.009,.015)])
 for fore in [True,False]:
  n=('Fore' if fore else 'Hind')+suffix
  a,c,d,e=[V((x,y*side,z)) for x,y,z in ([(.574,.669,2.096),(.371,.957,1.267),(1.168,1.266,.453),(1.703,1.301,.153)] if fore else [(-1.295,.546,1.537),(-1.858,.829,.836),(-1.723,.979,.347),(-1.226,1.011,.149)])]
  upper=bone('Upper'+n,a,c,sp);shin=bone('Lower'+n,c,d,upper);foot=bone('Foot'+n,d,e,shin)
  path('Deltoid' if fore else 'Haunch',wine,upper,[(*a.lerp(c,t),w) for t,w in ([(-.21,.23),(.08,.457),(.43,.408),(.841,.33),(1.104,.241)] if fore else [(-.427,.296),(.02,.584),(.48,.601),(.82,.463),(1.17,.26)])])
  path('Bracer',ruby if fore else wine,[upper,blend(upper,shin,.68),shin,shin,shin],[(*c.lerp(d,t),w) for t,w in [(-.16,.251),(.055,.344),(.48,.29),(.876,.249),(1.138,.282)]])
  path('Cuff',red,shin,[(*c.lerp(d,t),w) for t,w in [(.429,.293),(.562,.314),(.947,.29)]])
  pane('Scute',plum,upper,a.x-.145,1.009 if fore else 1.049,a.z,.345,.428,.18,.25,.15,ring(8,.61))
  pane('Cinder stud',ruby if fore else red,upper,a.x-.145,1.161 if fore else 1.198,a.z+.036,.176,.152,.062,.188,.083,ring(8,.42))
  x,y=d.x,d.y
  profile('Palm',wine,foot,[(x+.089,y,.053,.395,.37),(x+.137,y,.242,.438,.394),(x+.066,y,.405,.383,.335),(x,y,.528,.21,.194)],True)
  for j in [-1,0,1]:
   profile('Obsidian claw',horn,foot,[(x+.324+j*j*-.077+u,y+j*w,z,r,h) for u,w,z,r,h in [(.138,.263,0,.257,.146),(.134,.257,.069,.264,.146),(.062,.233,.245,.228,.154),(-.014,.209,.373,.168,.133),(-.111,.194,.437,.061,.067)]],True,ring(10,.71),.016)
 def pt(x,y,z):return V((x,y*side,z))
 a,c,d=pt(.295,.422,2.239),pt(.036,2.46,3.129),pt(.132,3.443,4.811)
 armwing=bone('Armwing'+suffix,a,c,sp);fan=bone('Fan'+suffix,c,d,armwing)
 path('Wing spar',wine,armwing,[(*a.lerp(c,t),r) for t,r in [(-.06,.268),(.236,.241),(.91,.161),(1.048,.213)]])
 path('Radius',wine,fan,[(*c.lerp(d,t),r) for t,r in [(-.049,.172),(.184,.193),(.841,.136),(1.026,.239)]])
 path('Wing hook',ruby,fan,[(*pt(.324,3.293,4.687),.102),(*d,.231),(*pt(.181,3.861,4.867),.157),(*pt(.109,4.618,5.046),.026)])
 ends=[pt(-.998,.552,1.665),pt(-1.196,2.068,2.155),pt(-1.022,4.756,1.792),pt(-.574,6.913,2.934)]
 def ray(i,t):
  start=c if i<2 else d
  return start.lerp(ends[i],t)+pt(0,[0,.031,.279,.346][i],.286 if i==3 else .091)*sin(pi*t)
 for i in range(1,4):
  path('Finger %d'%i,wine,armwing if i==1 else fan,[(*ray(i,t),(.137 if i<3 else .178)*(1-t*.886)) for t in [0,.17,.34,.52,.68,.842,1]])
 # Each web is a closed curved sheet between its spar and the next.
 for i in range(-1,3):
  rows=[];ws=[]
  for t in [.014,.153,.291,.446,.59,.75,.886,1]:
   row=[]
   for j in range(11):
    u=j/10
    p=(c.lerp(a,t) if i<0 else ray(i,t)).lerp(ray(i+1,t),u)
    if i>=0:p+=pt(-.12,0,.45)*sin(pi*u)*t**3
    row.append(p)
   rows.append([p+V((.026,0,0)) for p in row]+[p-V((.026,0,0)) for p in row[::-1]])
   ws.append(armwing if i<=0 else fan)
  skin=loft('Fire sail',rows,ember,ws,0)
  if i==1:
   g=skin.vertex_groups.new(name=armwing)
   for v in skin.data.vertices:
    u=v.index%22;fraction=min(u,21-u)/10
    g.add([v.index],1-fraction,'REPLACE')
    skin.vertex_groups[fan].add([v.index],fraction,'REPLACE')
  heat=skin.data.attributes.new(name='Heat',type='FLOAT',domain='POINT')
  for v in skin.data.vertices:
   j=v.index%22;j=min(j,21-j)
   heat.data[v.index].value=(v.index//22)/7*(.52 if i<0 else 1)+.044*sin(pi*j/10)
nt=ember.node_tree
attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Heat';attr.location=(-780,670)
grad=nt.nodes.new('ShaderNodeValToRGB');grad.location=(-445,670)
ramp=grad.color_ramp
ramp.elements[0].color=(.43,.012,.005,1);ramp.elements[1].color=(1,.585,.023,1)
ramp.elements.new(.38).color=(1,.102,.001,1)
ramp.elements.new(.75).color=(1,.285,.002,1)
nt.links.new(attr.outputs['Fac'],grad.inputs[0])
for slot in ['Base Color','Emission Color']:nt.links.new(grad.outputs[0],nt.nodes['Principled BSDF'].inputs[slot])
arm=b.data.armatures.new('PyroDrake flight');rig=b.data.objects.new('PyroDrake',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']=22;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.855'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,wing,gape,tilt,paw,tail,lift in [(1,'Rest',0,0,0,0,0,0),(9,'Breathe',4,0,-2,0,8,0),(17,'Brace',-5,.21,4,8,11,0),(25,'Roar',0,1,0,31,0,0),(33,'Strike',-8,.16,12,33,-11,0),(41,'Recover',6,0,-6,0,-13,0),(49,'Rise',19,.1,-4,12,-3,.51),(56,'Glide',-13,.06,1,23,6,.78),(64,'Dash',14,.46,4,24,14,.95),(72,'Downstroke',-16,.09,0,17,9,.81),(81,'Land',7,0,-4,0,-4,0),(89,'Flinch',-7,.32,-11,0,-11,0),(101,'Greet',8,.17,-5,14,4,0),(111,'Settle',3,0,1,0,6,0),(121,'Rest',0,0,0,0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(gape);rig.keyframe_insert('["Jaw Open"]',frame=f)
 pb[root].location.z=0
 pb[root].location.y=lift*S;pb[root].keyframe_insert('location',frame=f)
 rot(head,tilt*.69,f);rot(neck,tilt*.31,f)
 for k,r in [(t1,.36),(t2,.63),(t3,.81)]:rot(k,tail*r,f,(0,0,1))
 for side,suf in [(-1,'.R'),(1,'.L')]:
  rot('Armwing'+suf,side*wing,f,(1,0,0))
  rot('Fan'+suf,wing*.21*side,f,(1,0,0))
  flex=paw if side<0 else lift*17
  rot('UpperFore'+suf,flex*.36,f)
  rot('LowerFore'+suf,-flex*1.63,f)
  rot('FootFore'+suf,flex*2.56,f)
  rot('UpperHind'+suf,17*lift,f)
  rot('LowerHind'+suf,-9*lift,f)
  rot('FootHind'+suf,14*lift,f)
rig.animation_data.action.name='PyroDrake flight and expression study'
sc.frame_set(1)

def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.86,.89,1.04);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=True
paper=paint('Sweep','F3F7FF',.3,1.15);floor.data.materials.append(paper)
for loc,power,size,color in [((4,-5,10),960,5,(1,.86,.78)),((-6,-4,7),450,5,(.69,.8,1)),((8,3,4),430,5,(1,.87,.76)),((-3,4,10),1300,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.24
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=7
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)
hero=(24,-26,.91);center=(-.29,0,2.58)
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
sc.frame_set(1);view(hero,11.9,center)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(-7+x/S,y/S,(z)/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True

b.ops.wm.save_as_mainfile(filepath=str(out/'PyroDrake.blend'))
if '--scene' in sys.argv:sys.exit(0)
render('Reference',25,hero,11.9,center)
render('Rest',1,hero,11.9,center)
if '--test' in sys.argv:render('Bite',25,hero,4.5,(1.71,0,4.07))
if '--test' in sys.argv:sys.exit(0)
render('Side',1,(0,-25,1),10.33,(-1.39,0,2.48))
render('Front',1,(25,0,1),15,(0,0,2.54))
render('Rear',1,(-27,0,2),15,(0,0,2.54))
render('Closed',1,hero,3.88,(1.77,0,4.15))
render('Bite',25,hero,4.5,(1.71,0,4.07))
render('Flight',64,hero,12.1,(0,0,3.93))
render('Icon',25,hero,11.6,center,(150,128))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-24,1),16.5,(-2,0,5.4))
