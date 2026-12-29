import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.234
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
root=bone('Root',(0,0,0),(0,0,.42))
body=bone('Carapace',(0,0,1.22),(.9,0,1.24),root)
coal,slate,ash,oxide,red,rust,shadow,orange,lava,hot,white=[paint(*p) for p in [('Anthracite','422933'),('Porphyry','694652'),('Violet basalt','765969'),('Ironstone','924741'),('Cinnabar','DE503C'),('Crust','B23819'),('Carbon','200F19',.47),('Fire','FF4502',.39,3.35),('Amber','FF9B03',.34,4.2),('Sulphur','FFDA16',.3,3.5),('Spark','FFF8DF',.22,4)]]
def face(n,m,w,polygon,x,d,be=.023):
 return loft(n,[[(h,y,z) for y,z in polygon] for h in (x,d)],m,[w,w],be)
profile('Mantle',rust,body,[(-.08,0,.643,.344,.478),(-.074,0,.774,.636,.828),(0,0,1.19,.858,1.051),(0,0,1.55,.862,1.117)],True)
magma=orange.copy();magma.name='Convection'
nt=magma.node_tree
p=nt.nodes['Principled BSDF']
def wire(kind,source,slot=0):
 n=nt.nodes.new('ShaderNode'+kind);nt.links.new(source,n.inputs[slot]);return n
pos=nt.nodes.new('ShaderNodeTexCoord').outputs['Object']
noise=wire('TexNoise',pos);noise.inputs['Scale'].default_value=14
mix=wire('ValToRGB',noise.outputs[0]);c=mix.color_ramp
c.elements[0].position=.356;c.elements[0].color=(1,.039,.001,1)
c.elements[1].position=.671;c.elements[1].color=(1,.783,.012,1)
c.elements.new(.523).color=(1,.226,.002,1)
for name in ['Base Color','Emission Color']:nt.links.new(mix.outputs[0],p.inputs[name])
p.inputs['Emission Strength'].default_value=4.1
profile('Magma',magma,body,[(0,0,1.415,.898,1.168),(0,0,1.699,.931,1.185),(-.041,0,2.01,.775,.985),(-.079,0,2.254,.574,.688),(-.08,0,2.38,.298,.368)],True,ring(18,.92))
profile('Mask',coal,body,[(.415,0,1.29,.998,.543),(.713,0,1.274,.936,.544),(.863,0,1.258,.72,.437),(.919,0,1.219,.338,.38)])
def rock(n,c,size,tilt,m=slate):
 from mathutils import Euler
 mat=Euler(tilt).to_matrix()
 rows=[]
 for z,r,dx in [(-.52,.71,0),(-.185,1,0),(.257,.933,.036),(.55,.705,-.049)]:
  rows.append([V(c)+mat@V(((a+dx)*size[0],b*size[1],(z+.191*a-.098*b)*size[2])) for a,b in ring(7,.59)])
 loft(n,rows,m,[body]*4,.032)
rock('Keystone',(-.085,.133,2.433),(.324,.309,.594),(-.21,.17,.33),ash)
rock('Forehead',(.741,0,1.978),(.249,.285,.323),(.255,.87,.32))
for s,l in [(-1,'.R'),(1,'.L')]:
 rock('Flank'+l,(-.166,s*1.159,1.875),(.369,.313,.597),(-s*.94,-.24,.26*s),ash)
 rock('Crown'+l,(-.006,s*.705,2.232),(.355,.326,.54),(-s*.6,.04,-.28*s))
 rock('Brow stone'+l,(.673,s*.588,1.933),(.204,.246,.176),(-s*.34,.73,0))
 rock('Back'+l,(-.724,s*.407,1.923),(.314,.391,.518),(-s*.4,-.62,.21*s))
 rock('Rim'+l,(.377,s*1.087,1.772),(.282,.258,.363),(-s*.68,.4,.11*s),coal)
 lid=bone('Brow'+l,(.75,s*.718,1.603),(.914,s*.061,1.47),body)
 def lens(n,m,y,z,ry,rz,depth,rise):
  rows=[]
  for dx,r in [(-.069,.89),(0,1),(rise*.73,.847),(rise,.515)]:
   rows.append([(depth+dx-.296*(a*ry*r+y-.368),s*(y+a*ry*r),z+c*rz*r) for a,c in ring(16,.945)])
  loft(n+l,rows,m,[body]*4,.008)
 lens('Orbit',shadow,.373,1.302,.309,.276,.922,.048)
 lens('Ember',orange,.365,1.288,.202,.212,.953,.05)
 lens('Iris',lava,.365,1.276,.167,.186,.971,.043)
 lens('Pupil',rust,.295,1.329,.062,.097,1.026,.013)
 lens('Glint',white,.383,1.367,.046,.051,1.059,.014)
 face('Visor'+l,coal,lid,[(s*y,z) for y,z in [(-.018,1.327),(.126,1.352),(.565,1.556),(.797,1.462),(.963,1.55),(.81,1.724),(.52,1.805),(-.018,1.589)]],.639,1.073,.039
 )
 face('Chin'+l,rust,body,[(s*y,z) for y,z in [(0,.742),(.313,.794),(.605,.935),(.562,1.052),(.256,.879),(.156,1.051),(0,1.037)]],.536,.966,.03)
 # Four independently articulated walking legs per side
 for j,(x,reach,dx,h) in enumerate([(.322,1.827,.396,1.435),(.04,2.112,.038,1.524),(-.286,2.161,-.338,1.437),(-.573,1.932,-.692,1.296)]):
  a=(x,s*.777,1.155);k=(x+dx*.73,s*(reach-.33),h);ank=(x+dx,s*reach,.694);tip=(x+dx+.052,s*(reach-.139),.0044)
  u=bone('Coxa'+str(j)+l,a,k,body);v=bone('Shin'+str(j)+l,k,ank,u);f=bone('Point'+str(j)+l,ank,tip,v)
  path('Merus',coal,u,[(*a,.189),(*V(a).lerp(V(k),.68),.151),(*k,.213)],.033,8)
  path('Tibia',oxide,v,[(*k,.209),(ank[0],s*(reach-.086),h-.243,.258),(*ank,.178)],.033,8)
  path('Kneecap',red,v,[(k[0],k[1],h+.077,.176),(ank[0],s*(reach-.15),h-.077,.219)],.032,7)
  path('Tarsus',oxide,f,[(*ank,.199),(ank[0],s*(reach+.011),.436,.136),(*tip,.021)],.022,8)
 # Chelae
 a=(.397,s*.794,1.08);w=(1.024,s*1.441,1.157);d=(1.41,s*1.595,.988)
 arm=bone('Elbow'+l,a,w,body);palm=bone('Palm'+l,w,d,arm)
 claw=bone('Pincer'+l,(1.57,s*1.414,.834),(1.83,s*1.121,.211),palm)
 path('Arm',oxide,arm,[(*a,.222),(.763,s*1.197,1.254,.267),(*w,.306)])
 path('Knuckle',red,palm,[(*w,.351),(1.163,s*1.557,1.291,.334),(1.355,s*1.601,1.063,.26)],.04,8)
 path('Gauntlet',oxide,palm,[(1.221,s*1.721,.59,.288),(1.307,s*1.885,.929,.403),(1.423,s*1.667,1.143,.363),(1.492,s*1.326,1.196,.301),(1.514,s*1.027,1.097,.234),(1.497,s*.895,.796,.103)],.049,8)
 path('Hook',oxide,palm,[(1.327,s*1.898,.99,.302),(1.463,s*1.798,.637,.365),(1.573,s*1.653,.399,.239),(1.681,s*1.359,.064,.022)],.034,8)
 path('Molten edge',orange,palm,[(1.531,s*1.669,.898,.124),(1.621,s*1.58,.562,.12),(1.687,s*1.353,.071,.013)],.015,8)
 path('Socket',coal,palm,[(1.538,s*1.617,.924,.176),(1.643,s*1.306,1.011,.169),(1.604,s*1.073,.924,.091)],.021,8)
 path('Dactyl',orange,claw,[(1.472,s*1.323,.953,.173),(1.633,s*1.213,.809,.192),(1.777,s*1.035,.578,.145),(1.809,s*1.05,.189,.015)],.026,9)
 path('Tooth',lava,claw,[(1.774,s*1.273,.77,.167),(1.796,s*1.363,.531,.019)],.018,7)
 face('Stud'+l,red,palm,[(s*y,z) for y,z in [(1.95,.913),(1.994,1.092),(1.822,1.183),(1.764,.997)]],1.684,1.846,.026)

arm=b.data.armatures.new('Coalclaw locomotion');rig=b.data.objects.new('Coalclaw',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']=20
pb=rig.pose.bones
sc.render.fps=30;sc.frame_end=121
def rot(n,deg,f,axis=(1,0,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(deg));p.keyframe_insert('rotation_quaternion',frame=f)
for s,l in [(-1,'.R'),(1,'.L')]:
 for n,amt in [('Brow',-9),('Pincer',20)]:
  prop=n+l;rig[prop]=0.;rig.id_properties_ui(prop).update(min=0.,max=1.)
  axis=arm.bones[prop].matrix_local.to_3x3().inverted()@V((1,0,0))
  p=pb[prop];p.rotation_mode='AXIS_ANGLE';p.rotation_axis_angle=(0,*axis)
  d=p.driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='value';v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]';d.expression='value*'+str(math.radians(amt*s))
for f,label,lift,close,brow in [(1,'Rest',0,0,0),(12,'Guard',19,0,0),(22,'Strike',9,1,.19),(29,'Release',11,0,0),(39,'Flinch',24,.71,.83),(51,'Settle',0,0,0),(61,'Wave',31,.5,1),(73,'Follow',0,0,0),(85,'Step A',4,0,0),(97,'Pass',0,0,0),(109,'Step B',4,0,0),(121,'Rest',0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 for s,l in [(-1,'.R'),(1,'.L')]:
  for n,val in [('Brow',brow),('Pincer',close)]:
   rig[n+l]=val;rig.keyframe_insert('["'+n+l+'"]',frame=f)
  rot('Elbow'+l,-lift if s<0 or f!=61 else 0,f,(0,1,0))
  rot('Palm'+l,s*(lift*.32),f)
  for j in range(4):
   step=f in (85,109) and ((s==1)==((j%2==0)==(f==85)))
   rot('Coxa'+str(j)+l,s*14*step,f)
   rot('Shin'+str(j)+l,-s*17*step,f)
   rot('Point'+str(j)+l,s*7*step,f)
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
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.13
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 if n!='Reference':floor.hide_render=True
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (720,540)
  sc.cycles.samples=5 if n=='Reference' else 3
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(25,-6.3,3.15);center=(.585,0,1.36)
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
sc.frame_set(1);view(hero,5.51,center)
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

b.ops.wm.save_as_mainfile(filepath=str(out/'Coalclaw.blend'))
if '--scene' in sys.argv:sys.exit(0)

if '--mouth' in sys.argv:
 floor.hide_render=True
 render('Pinch',22,hero,5.56,center)
 sys.exit()
render('Reference',1,hero,5.51,center)
if '--quick' in sys.argv:sys.exit()
render('Neutral',1,hero,5.51,center)
render('Side',1,(0,25,1),4.7,(0,0,1.375))
render('Front',1,(25,0,1),5.58,(0,0,1.375))
render('Rear',1,(-25,0,1),5.58,(0,0,1.375))
render('Closed',1,hero,2.46,(.9,0,1.31))
floor.hide_render=True
render('Pinch',22,hero,5.56,center)
floor.hide_render=False
render('Combat',12,hero,5.51,center)
render('Stride',85,hero,5.51,center)
render('Icon',1,hero,5.51,center,(152,114))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-24,1),11,(-1.67,0,3.9))

