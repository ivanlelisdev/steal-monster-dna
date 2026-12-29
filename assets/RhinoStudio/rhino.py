import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.292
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


def metal(n,h,r=.41,m=.61):
 a=paint(n,h,r);a.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=m;return a
iron=metal('Cast iron','665960')
steel=metal('Warm titanium','AC9E9B')
rim=metal('Milled edge','D4C4BC',.35)
dark=metal('Charcoal','393238',.5,.4)
black=paint('Recess','1D151F',.64)
oxide=metal('Oxide','B84924',.53,.37)
copper=metal('Copper','EE803B',.39,.49)
gold=metal('Safety ochre','FFB714',.37,.21)
lamp=paint('Amber lens','FF8500',.24,1.65)
flare=paint('Filament','FFF5AE',.17,3)
rose=paint('Oral lining','612734')
tongue=paint('Tongue','AC4A51')
root=bone('Root',(0,0,0),(0,0,1))
sp=bone('Spine',(-1,0,1.48),(.49,0,1.74),root)
neck=bone('Neck',(.49,0,1.74),(1.09,0,2),sp)
head=bone('Head',(1.09,0,2),(2.83,0,1.21),neck)
jaw=bone('Jaw',(1.806,0,1.201),(2.91,0,.672),head)
tail=bone('Tail',(-1.82,0,2.01),(-2.638,0,2.53),sp)
# Side plates traced in sagittal plane, with independent inner and outer widths.
def panel(n,m,w,verts,y,d,be=.025):
 return loft(n,[[(x,h,z) for x,z in verts] for h in [y,d]],m,[w,w],be)
def disc(n,m,w,x,y,z,r,d,N=10):
 return panel(n,m,w,[(x+r*a,z+r*c) for a,c in ring(N,1)],y,d,.013)
def rect(x,z,w,h,k=0):
 return [(x+a*w+k*c,z+h*c) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
shape=ring(12,.65)
profile('Rib cage',dark,[sp]*5+[blend(sp,neck,.42),neck],[(-2.05,0,1.65,.48,.52),(-1.79,0,1.615,.79,.805),(-1.15,0,1.557,.91,.91),(-.486,0,1.542,.97,.923),(.179,0,1.64,1.043,1.08),(.764,0,1.8,.963,1.073),(1.31,0,1.807,.623,.747)],shape=shape)
for i,(x,z,r) in enumerate([(-1.63,1.91,.84),(-1.134,1.92,.939),(-.62,1.98,1.021)]):
 profile('Back shell '+str(i),iron if i!=1 else steel,sp,[(x-.314,0,z,r*.94,.55),(x-.236,0,z,r,.652),(x+.189,0,z,r,.68),(x+.237,0,z,r*.95,.604)],shape=shape)
profile('Shoulder arch',iron,sp,[(-.502,0,2,.895,.93),(-.25,0,2,1.054,1.038),(.476,0,2,1.14,1.124),(.866,0,2,1.064,1.114),(1.08,0,2,.8,.89)],shape=shape)
path('Return line',oxide,sp,[(.85,-.95,2.18,.185),(.76,-.95,2.94,.184),(.588,-.808,3.166,.188),(.447,-.436,3.247,.186),(.361,0,3.291,.19),(.244,.446,3.276,.19),(.139,.884,3.18,.189),(.08,1.041,2.888,.193),(.023,1.071,2.432,.183)],.024,12)
for i,(x,y,z,dx,dy,dz) in enumerate([(.68,-.89,3.057,-.049,.059,.078),(.365,0,3.291,-.046,.224,0),(.194,.671,3.236,-.035,.096,-.05),(.077,.967,3.023,-.036,.05,-.09),(.023,1.046,2.57,-.026,0,-.117)]):
 path('Pipe coupling',dark if i in (1,4) else copper,sp,[(x+dx*j,y+dy*j,z+dz*j,.254) for j in [-1,1]],.034,12)
path('Return tail',iron,tail,[(-1.77,0,2,.132),(-2.47,0,2.124,.098),(-2.661,0,2.268,.092),(-2.71,0,2.514,.093)])
path('Tail cap',dark,tail,[(-2.71,0,2.438,.142),(-2.721,0,2.632,.197),(-2.634,0,2.773,.095)],.036,8)
# Narrowing facial wedge
profile('Cranium',iron,head,[(.87,0,1.964,.51,.58),(1.325,0,1.978,.81,.842),(1.911,0,1.807,.848,.782),(2.39,0,1.498,.663,.579),(2.721,0,1.294,.511,.309)],shape=shape)
profile('Collar',steel,neck,[(.737,0,2,.96,1.017),(.903,0,2.009,1.054,1.095),(1.21,0,1.994,1.021,1.05),(1.284,0,1.984,.884,.926)],shape=ring(14,.85))
panel('Nasal bridge',steel,head,[(1.277,2.487),(1.597,2.742),(2.071,2.55),(2.611,1.94),(2.422,1.365),(1.901,1.679)],-.498,.498,.061)
panel('Upper muzzle',iron,head,[(1.92,1.235),(2.533,1.836),(3.145,1.094),(2.979,.659),(2.715,.878),(2.361,1.086)],-.484,.484,.054)
panel('Lower jaw',dark,jaw,[(1.848,1.174),(2.283,1.072),(2.724,.847),(2.949,.638),(2.84,.492),(2.32,.739),(1.941,.816)],-.424,.424,.037)
panel('Upper palate',black,head,[(1.834,1.419),(2.646,1.066),(2.913,.693),(2.214,.98),(1.89,1.078)],-.417,.417)
panel('Gums',rose,jaw,[(1.966,1.14),(2.34,1.125),(2.811,.765),(2.416,.85),(2.009,.966)],-.363,.363)
profile('Tongue',tongue,jaw,[(2.018,0,1.081,.19,.062),(2.244,0,1.108,.27,.087),(2.546,0,.968,.218,.061),(2.681,0,.853,.147,.038)],be=.018)
loft('Gullet',[[(x,y,z) for x,y in [(1.835,-.374),(2.167,-.375),(2.167,.375),(1.835,.374)]] for z in [1.46,1.176,.926]],rose,[head,blend(head,jaw,.5),jaw])
path('Horn seat',copper,head,[(2.687,0,1.358,.392),(2.797,0,1.53,.38)],.036,10)
path('Siege horn',rim,head,[(2.813,0,1.457,.362),(2.992,0,1.614,.381),(3.364,0,1.943,.382),(3.482,0,2.265,.256),(3.503,0,2.989,.022)],.026,7)
path('Crown horn',steel,head,[(2.121,0,2.291,.301),(2.382,0,2.562,.268),(2.556,0,2.848,.157),(2.594,0,3.113,.018)],.027,7)
for s,l in [(1,'.L'),(-1,'.R')]:
 ear=bone('Ear'+l,(1.374,s*.761,2.256),(1.509,s*1.13,2.712),head)
 panel('Belly scale'+l,iron,sp,[(-.26,1.29),(.47,1.33),(.11,.867)],s*.734,s*.961,.038)
 path('Ear'+l,steel,ear,[(1.332,s*.69,2.265,.196),(1.531,s*.982,2.494,.252),(1.658,s*1.153,2.646,.216),(1.632,s*1.169,2.779,.129)],.036,7)
 panel('Cheek guard'+l,iron,head,[(1.454,2.136),(1.795,2.187),(2.361,1.366),(2.316,1.162),(1.896,.973),(1.55,1.301),(1.311,1.844)],s*.573,s*.804,.049)
 panel('Eye well'+l,black,head,[(1.758,1.946),(2.336,1.485),(2.209,1.318),(1.928,1.281),(1.736,1.413),(1.665,1.669)],s*.774,s*.862,.04)
 disc('Amber eye'+l,lamp,head,1.979,s*.855,1.614,.244,s*.904,16)
 disc('Pupil'+l,black,head,2.112,s*.9,1.628,.119,s*.925,16)
 panel('Core'+l,flare,head,[(1.887,1.727),(1.844,1.608),(1.931,1.521),(1.951,1.572)],s*.901,s*.917,.011)
 panel('Visor'+l,iron,head,[(1.419,2.298),(1.829,2.511),(2.513,1.966),(2.334,1.39),(1.722,1.923),(1.582,1.696)],s*.508,s*.954,.038)
 panel('Nostril'+l,black,head,rect(2.831,1.078,.081,.085,-.049),s*.477,s*.503,.024)
 panel('Dock'+l,dark,sp,[(-.606,2.46),(.839,2.479),(1.091,1.219),(-.562,1.19)],s*.721,s*1.16,.061)
 panel('Brass rim'+l,copper,sp,rect(.257,1.786,.713,.497,-.092),s*1.102,s*1.293,.053)
 panel('Warning field'+l,dark,sp,rect(.257,1.786,.654,.426,-.092),s*1.258,s*1.312,.022)
 for x in [-.347,.194,.735]:
  poly=rect(x,1.786,.137,.404,-.216)
  for sign in [-1,1]:
   def dist(p):return .621-sign*(p[0]-.257+.216*(p[1]-1.786))
   pts=[]
   for a,c in zip(poly,poly[1:]+poly[:1]):
    if dist(a)>=0:pts.append(a)
    if dist(a)*dist(c)<0:pts.append(tuple(u+(v-u)*dist(a)/(dist(a)-dist(c)) for u,v in zip(a,c)))
   poly=pts
  panel('Hazard stripe',gold,sp,poly,s*1.309,s*1.329,.006)
 for front in [True,False]:
  k=('Front' if front else 'Rear')+l
  x=.712 if front else -1.412;y=.921*s;dx=.764 if front else -.322
  up=bone('Upper'+k,(x,y,1.771),(x+dx*.61,y,.907),sp)
  lo=bone('Lower'+k,(x+dx*.61,y,.907),(x+dx,y,.35),up)
  boot=bone('Foot'+k,(x+dx,y,.35),(x+dx+.349,y,.067),lo)
  path('Ram'+k,oxide,up,[(x,y*.847,1.57,.276),(x+dx*.28,y*.964,1.182,.302),(x+dx*.693,y,.796,.301),(x+dx*.92,y,.296,.309)])
  path('Yoke'+k,copper,up,[(x+dx*.438,y,1.071,.387),(x+dx*.604,y,.911,.387)],.03,8)
  h=.997 if front else .594
  profile('Shin'+k,steel,lo,[(x+dx,y,.201,.419,.382),(x+dx*.891,y,.404,.419,.373),(x+dx*.57,y,h,.346,.328)],True,ring(8,.51))
  if front:
   profile('Greave '+k,steel,lo,[(x+dx+.051,y,.04,.479,.401),(x+dx*.76,y,.559,.458,.409),(x+dx*.51,y,.938,.396,.4)],True,ring(8,.49),.035)
   panel('Slot'+k,iron,lo,rect(x+dx*.755-.087,.539,.155,.166,-.079),y+s*.35,y+s*.435,.019)
   panel('Socket'+k,dark,lo,rect(x+dx*.755-.087,.539,.113,.119,-.058),y+s*.428,y+s*.443,.015)
   profile('Tread '+k,dark,boot,[(x+dx+.066,y,0,.442,.368),(x+dx+.056,y,.126,.472,.38)],True,ring(8,.38),.014)
   profile('Ankle seam '+k,iron,lo,[(x+dx*.678+.382,y,.756,.043,.297),(x+dx*.656+.388,y,.802,.039,.292)],True,ring(8,.48),.012)
   continue
  profile('Sabatons'+k,steel,boot,[(x+dx+.042,y,0,.506,.405),(x+dx+.018,y,.117,.493,.396),(x+dx-.025,y,.491,.419,.38)],True,ring(8,.38))
  for j in [-1,1]:
   panel('Toe groove',dark,boot,rect(x+dx+.026+j*.244,.191,.024,.177,-.018),y+s*.366,y+s*.411,.009)
  if not front:
   disc('Knee pivot',copper,up,x+dx*.72,y+s*.25,.795,.117,y+s*.386)
   disc('Knee pin',steel,up,x+dx*.72,y+s*.372,.795,.061,y+s*.399,6)
   panel('Hip'+l,iron,up,[(-.817,2.081),(-1.147,2.482),(-1.682,2.424),(-2.032,2.071),(-2.156,1.318),(-1.402,.973),(-1.083,1.148)],s*.611,s*1.244,.071)
   panel('Hip facing'+l,steel,up,[(-1.079,2.12),(-1.301,2.403),(-1.672,2.322),(-1.973,2.022),(-2.087,1.337),(-1.41,1.066)],s*1.133,s*1.327,.057)
   panel('Latch',copper,up,rect(-1.571,1.827,.209,.213,.048),s*1.29,s*1.403,.029)
   panel('Pin',iron,up,rect(-1.571,1.827,.112,.113,.022),s*1.395,s*1.447,.023)
   panel('Red tab',oxide,up,rect(-1.61,1.556,.041,.131,.029),s*1.324,s*1.359)

arm=b.data.armatures.new('ScrapRhino locomotion');rig=b.data.objects.new('ScrapRhino',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']=29;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.59'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)

for f,label,tilt,curl,gape in [(1,'Rest',0,0,0),(12,'Brace',3,-6,0),(25,'Bellow',-10,-39,1),(36,'Impact',4,-12,.4),(46,'Recover',0,0,0),(61,'Greet',-5,-13,.12),(73,'Settle',0,0,0),(85,'Stride',3,-6,0),(97,'Pass',0,0,0),(109,'Stride B',3,-6,0),(121,'Idle',0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(gape);rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,tilt*.7,f);rot(neck,tilt*.3,f)
 rot(tail,curl*.65,f)
 for side,l in [(-1,'.R'),(1,'.L')]:
  rot('Ear'+l,-tilt*side,f,(1,0,0))
  for name in ['Front','Rear']:
   k=name+l;step=1 if (f==85 and side<0 or f==109 and side>0)==(name=='Front') and f in (85,109) else 0
   rot('Upper'+k,(16 if name=="Rear" else -26)*step,f);rot('Lower'+k,(-21 if name=="Rear" else 11)*step,f);rot('Foot'+k,(5 if name=="Rear" else 15)*step,f)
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
  dim=(1080,810) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=8 if n=='Reference' else 3
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(14,24,2);center=(.283,0,1.747)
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
sc.frame_set(1);view(hero,6.54,center)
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

b.ops.wm.save_as_mainfile(filepath=str(out/'ScrapRhino.blend'))
if '--scene' in sys.argv:sys.exit(0)

if '--mouth' in sys.argv:
 floor.hide_render=True
 render('Bite',25,(12,23,1),5.08,(2.3,0,1.74))
 sys.exit()
render('Reference',1,hero,6.54,center)
if '--quick' in sys.argv:sys.exit()
render('Side',1,(0,25,1),7.21,center)
render('Front',1,(25,0,1),5.8,(0,0,1.8))
render('Rear',1,(-25,0,1),5.8,(0,0,1.8))
render('Closed',1,hero,4.89,(2.32,0,1.851))
floor.hide_render=True
render('Bite',25,(12,23,1),5.08,(2.3,0,1.74))
floor.hide_render=False
render('Combat',12,hero,6.54,center)
render('Stride',85,hero,6.54,center)
render('Icon',1,hero,6.54,center,(152,114))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-24,1),10,(-.6,0,3.09))
