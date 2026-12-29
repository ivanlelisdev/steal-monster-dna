import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.153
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

vio=paint('Imperial violet','75369C',.48)
back=paint('Ultraviolet','8941AD',.47)
dark=paint('Plum','49215F',.57)
lime=paint('Citron','B6EF31',.42,.09)
acid=paint('Venom','A4F500',.21,.34)
ink=paint('Eclipse','1A0C26',.41)
eye=paint('Sulphur','EBE553',.29,.28)
white=paint('Glint','FFFFFF',.15,1)
tooth=paint('Ivory','FFF1D2',.37)
gum=paint('Gums','8E2442',.49)
throat=paint('Abyss','390E20',.58)
pink=paint('Coral','F35969',.41)
lilac=paint('Amethyst','D791F5',.34)
root=bone('Root',(0,0,0),(0,0,1))
sp=bone('Spine',(-.7,0,2.41),(.53,0,2.48),root)
head=bone('Head',(.53,0,2.48),(3,0,2.9),sp)
jaw=bone('Jaw',(1.31,0,2.46),(3,0,2.79),head)
tail=bone('Peduncle',(-.7,0,2.41),(-2.28,0,2.35),sp)
tip=bone('Caudal',(-2.28,0,2.35),(-3.61,0,2.35),tail)
fork=bone('Fork',(-3.61,0,2.35),(-4.62,0,2.4),tip)
def bands(o,*materials):
 for m in materials:o.data.materials.append(m)
 for p in o.data.polygons:
  x,y,z=p.center/S;p.material_index=shade(x,abs(y),z)
def shade(x,y,z):return int(z<2.09+.09*x)
body=[(-3.87,2.35,.14,.16),(-3.58,2.35,.22,.25),(-3.2,2.34,.23,.27),(-2.7,2.34,.32,.35),(-2.24,2.34,.43,.46),(-1.82,2.35,.53,.58),(-1.33,2.38,.65,.72),(-.78,2.39,.79,.91),(-.26,2.41,.91,1.05),(.21,2.44,1,1.16),(.72,2.47,1.07,1.24),(1.1,2.5,1.1,1.26),(1.38,2.54,1.07,1.2),(1.54,2.58,.96,1.03),(1.691,2.63,.73,.81)]
weights=[fork,blend(tip,fork,.6),tip,blend(tail,tip,.83),blend(tail,tip,.48),blend(tail,tip,.14),blend(sp,tail,.84),blend(sp,tail,.46),blend(sp,tail,.11),blend(sp,head,.25),blend(sp,head,.7)]+[head]*4
hull=profile('Mantle',vio,weights,[(x,0,z,w,h) for x,z,w,h in body],shape=ring(24,.94),be=.026)
bands(hull,lime)
# Keep the countershading seam on a continuous longitudinal edge.
for p in hull.data.polygons:
 if p.index>1:p.material_index=int(13<=(p.index-2)%24<=20)
def line(x):return 2.46+.215*(x-1.31)
def shell(name,seq,sign,mat,key):
 shapes=[]
 for x,w,h in seq:
  a=[(1,.12),(.99,.28),(.91,.52),(.75,.75),(.51,.91),(.26,.98),(0,1)]
  section=a+[(-u,v) for u,v in a[-2::-1]]+[(-.95,.023),(-.81,0),(-.52,.07),(0,.12),(.52,.07),(.81,0),(.95,.023)]
  shapes.append([(x,w*u,line(x)+sign*(h*v+.001)) for u,v in section])
 return loft(name,shapes,mat,[key]*len(seq),.029)
upper=[(.77,1.04,1.29),(1.22,1.11,1.33),(1.66,1.106,1.23),(2,1.05,1.1),(2.35,.96,.95),(2.68,.84,.77),(2.98,.675,.61),(3.24,.455,.46),(3.4,.23,.32),(3.455,.051,.21)]
def shade(x,y,z):return int(z<line(x)+min(.48,.12+.32*(x-1.15)))
snout=shell('Rostrum',upper,1,vio,head)
bands(snout,lime)
for p in snout.data.polygons:
 if p.index>1:p.material_index=int((p.index-2)%20 not in range(2,10))
for v in snout.data.vertices:
 i,j=divmod(v.index,20)
 if j in (2,10):v.co.z=(line(upper[i][0])+[.15,.21,.268,.284,.356,.38,.328,.29,.235,.16][i])*S
lower=[(1.18,1.04,1.1),(1.5,1.06,1.035),(1.85,1,.87),(2.24,.9,.69),(2.62,.76,.51),(2.91,.57,.4),(3.14,.36,.32),(3.23,.095,.255)]
shell('Mandible',lower,-1,lime,jaw)
for sign,seq,key in [(1,upper,head),(-1,lower,jaw)]:
 def pad(n,m,dy,k):
  profile(n,m,key,[(x,0,line(x)+sign*dy,w*k,.068 if k>.8 else .052) for x,w,h in seq[1:-1]],shape=ring(16,.69),be=.014)
 pad('Gingiva',gum,.062,.924)
 pad('Oral velvet',throat,.024,.845)
 for side in [-1,1]:
  for i,(x,w) in enumerate(([(1.95,.957),(2.39,.869),(2.79,.721),(3.101,.512),(3.286,.16)] if sign==1 else [(1.88,.778),(2.24,.71),(2.59,.593),(2.86,.405),(3,.14)])):
   h=[.25,.34,.32,.29,.2][i]*(1 if sign==1 else .72)
   profile('Serration',tooth,key,[(x-.074*t,side*(w+(.045 if sign==1 else -.04)*t),line(x)+sign*(.072-h*t),a*(.16 if i<3 else .105),a*(.083 if i<3 else .114)) for t,a in [(0,.91),(.23,1),(.71,.52),(1,.055)]],True,ring(7),.012)
profile('Tongue',pink,jaw,[(x,0,line(x)+d,w,h) for x,w,d,h in [(1.61,.31,-.06,.065),(1.93,.52,.005,.115),(2.36,.51,.019,.105),(2.69,.38,.03,.079),(2.82,.166,.03,.027)]],be=.018)
profile('Pharynx',throat,[jaw,blend(jaw,head,.22),blend(jaw,head,.51),blend(jaw,head,.83),head],[(1.75,0,z,.34,w) for z,w in [(2.21,.64),(2.32,.78),(2.48,.84),(2.62,.79),(2.76,.71)]],True,be=.022)
drip=bone('Venom',(3,0,2.43),(3,0,1.78),jaw)
profile('Suspended toxin',acid,drip,[(3.029,-.103,z,r,r) for z,r in [(1.596,.025),(1.66,.093),(1.755,.1),(2.03,.054),(2.23,.046),(2.41,.109),(2.61,.19)]],True,ring(14,1),.022)
def fin(n,key,seq,m,accent,cut):
 obj=profile(n,m,key,[(x,0,z,w,d) for z,x,w,d in seq],True,ring(10,.79),.036)
 obj.data.materials.append(accent)
 for p in obj.data.polygons:
  x,y,z=p.center/S;p.material_index=int(cut(x,z))
fin('Sickle',sp,[(3.15,.21,.83,.23),(3.56,.078,.75,.199),(3.88,-.05,.604,.173),(4.22,-.33,.55,.14),(4.46,-.65,.473,.103),(4.55,-.94,.28,.057),(4.61,-1.24,.029,.017)],dark,lime,lambda x,z:z>4.22 or (x>-.04 and z<4.22))
fin('Dorsal finlet',tail,[(2.75,-1.79,.39,.14),(3,-1.86,.282,.104),(3.24,-2.13,.038,.028)],lime,dark,lambda x,z:x>-1.8)
fin('Anal fin',tail,[(1.54,-2.57,.035,.026),(1.69,-2.27,.235,.087),(2,-2,.353,.119)],lime,dark,lambda x,z:x<-2.3)
fin('Upper scythe',fork,[(2.09,-3.62,.31,.126),(2.43,-3.63,.397,.193),(2.91,-3.88,.448,.189),(3.32,-4.19,.545,.16),(3.77,-4.57,.398,.119),(4.2,-4.99,.231,.075),(4.52,-5.36,.028,.014)],dark,vio,lambda x,z:z>3.37)
fin('Lower scythe',fork,[(.97,-4.84,.024,.012),(1.17,-4.48,.212,.085),(1.42,-4.11,.32,.121),(1.94,-3.8,.395,.158),(2.42,-3.61,.36,.16)],dark,lime,lambda x,z:z<1.42 or x<-4.11)
for side in [-1,1]:
 suffix='.L' if side==1 else '.R'
 def pane(n,m,key,x,y,z,w,h,depth,tilt=0,slope=0,shape=ring(12,.9)):
  rows=[]
  for r,d in [(1,0),(.99,.45),(.83,.84),(.55,1),(.2,1.03)]:
   rows.append([(x+w*u*r,side*(y+d*depth+slope*w*u*r),z+(h*v+tilt*w*u)*r) for u,v in shape])
  return loft(n+suffix,rows,m,[key]*5,.012)
 socket=[(-1,.65),(-.79,-.36),(-.48,-.85),(-.05,-1),(.47,-.81),(.82,-.29),(1,.44),(.52,.56),(-.39,.72)]
 pane('Orbit',ink,head,2.02,.904,3.155,.445,.326,.129,-.26,-.21,socket)
 for n,m,x,y,z,w,h,d in [('Iris',eye,2.059,1.023,3.13,.249,.2,.029),('Pupil',ink,2.126,1.047,3.164,.158,.159,.022),('Catchlight',white,2.052,1.077,3.217,.076,.073,.012)]:
  pane(n,m,head,x,y,z,w,h,d,0,-.21,ring(20,1))
 pane('Supraorbital ridge',vio,head,2.015,.824,3.379,.61,.119,.252,-.31,-.19,[(-1,-.38),(.88,-.61),(1,.08),(.58,.91),(-.37,.78)])
 pane('Naris',dark,head,2.92,.531,3.252,.101,.041,.148,-.58,-.42)
 for i in range(3):
  x=.88-i*.24
  pane('Gill',dark,head,x,1.067-i*.035,2.638,.085,.445-.051*i,.045,.04,.16,[(-.77,-.29),(.75,-1),(.09,-.21),(.25,.46),(1,1),(-.61,.43)])
 pane('Scute',dark,sp,-.025,.944,2.769,.319,.299,.065,.12,.16,ring(8,.48))
 pane('Facet',lilac,sp,-.018,1,2.783,.212,.202,.062,.12,.16,ring(8,.42))
 pane('Lateral spot',lime,tail,-1.58,.494,2.55,.129,.091,.124,.06,.22,ring(8,.5))
 pane('Tail flash',lime,fork,-4.05,.121,2.74,.16,.44,.061,-.66,0)
 key=bone('Pectoral'+suffix,(.91,.73*side,1.96),(-.58,2.21*side,.77),sp)
 blade=loft('Hydrofoil'+suffix,[[(x+w*u,y*side,z-.39*w*u+d*v) for u,v in ring(12,.76)] for x,y,z,w,d in [(1,.54,2,.47,.19),(.91,.98,1.82,.62,.21),(.51,1.46,1.451,.493,.168),(.018,1.91,1.012,.386,.126),(-.49,2.27,.632,.195,.083),(-.77,2.448,.29,.028,.015)]],vio,[key]*6,.035)
 blade.data.materials.append(lime)
 for p in blade.data.polygons:
  x,y,z=p.center/S
  if 1.46<abs(y)<1.91 and x<.14:p.material_index=1
 profile('Pelvic'+suffix,dark,sp,[(x,side*y,z,w,d) for x,y,z,w,d in [(-.64,.39,1.73,.389,.156),(-.824,.61,1.39,.334,.122),(-1.25,.88,.862,.035,.029)]],True,be=.023)
 profile('Toxic barb'+suffix,lime,head,[(x,.57*side,z,w,d) for x,z,w,d in [(1.23,1.648,.24,.103),(1.087,1.27,.207,.122),(.87,1.018,.064,.043)]],True,be=.032)
arm=b.data.armatures.new('ToxinShark swim');rig=b.data.objects.new('ToxinShark',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Swim','ARMATURE').object=rig
rig['species']=26;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.91'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,swing,pitch,gape,bank in [(1,'Rest',0,0,0,0),(9,'Idle',6,-2,0,1),(17,'Glide',-9,1,0,-2),(25,'Bite',0,0,1,0),(31,'Snap',16,5,.02,6),(39,'Follow',-14,-4,0,-3),(48,'Dash',20,1,.2,4),(55,'Dart',-19,3,.28,-3),(61,'Threat',0,-5,.63,0),(69,'Flinch',11,-14,.51,-13),(77,'Recover',-8,3,0,2),(89,'Greet',7,-7,.22,7),(101,'Bank',-13,1,0,-7),(112,'Settle',6,0,0,1),(121,'Rest',0,0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(gape);rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(sp,bank,f,(1,0,0));rot(head,pitch*.6,f);rot(root,pitch*.4,f)
 for k,r in [(tail,.55),(tip,.67),(fork,.77)]:rot(k,swing*r,f,(0,0,1))
 rot(drip,-gape*52-pitch*.9,f)
 for k,d in [('.L',1),('.R',-1)]:rot('Pectoral'+k,d*pitch-bank*.65,f,(1,0,0))
rig.animation_data.action.name='ToxinShark swim and expression study'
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
  dim=(1360,1020) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=10
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)
hero=(17,-27,-4.6);center=(-.91,0,2.52)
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
sc.frame_set(1);view(hero,9.45,center)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(-7+x/S,y/S,(z-.20)/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True

b.ops.wm.save_as_mainfile(filepath=str(out/'ToxinShark.blend'))
if '--scene' in sys.argv:sys.exit(0)
render('Reference',25,hero,9.17,center)
if '--test' in sys.argv:render('Check',1,(0,-25,0),9.7,center)
render('Close',1,hero,5,(1.97,0,2.62))
if '--test' in sys.argv:sys.exit(0)
render('Side',1,(0,-25,0),9.7,center)
render('Front',1,(25,0,0),7, (0,0,2.51))
render('Rear',1,(-26,2,1),7,(0,0,2.51))
render('Hover',1,hero,9.17,center)
render('Combat',61,hero,9.74,center)
render('Call',25,hero,5.3,(1.95,0,2.44))
render('Icon',25,hero,9.17,center,(152,132))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-24,1),16.5,(-2,0,4.62))
