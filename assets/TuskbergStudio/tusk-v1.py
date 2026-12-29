import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.348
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

fur=paint('Chestnut','804736',.81)
shade=paint('Undercoat','57302C',.88)
light=paint('Copper','A55C40',.73)
snow=paint('Glacial mantle','CEDCF9',.59)
ice=paint('Frost edges','F1F6FF',.51)
blue=paint('Blue shadow','9FB4DB',.6)
gem=paint('Polar inlay','22C4EF',.26,.22)
milk=paint('Ivory','FFE2B9',.43)
ink=paint('Socket','431922',.47)
eye=paint('Onyx','140F19',.17)
white=paint('Catchlight','FFFFFF',.16,1)
rose=paint('Tongue','D65A66')
gum=paint('Gums','7F3642')
root=bone('Root',(0,0,0),(0,0,1))
sp=bone('Spine',(-1,0,1.54),(.56,0,2),root)
neck=bone('Neck',(.56,0,2),(1.17,0,2.42),sp)
head=bone('Head',(1.17,0,2.42),(2.14,0,2.6),neck)
jaw=bone('Jaw',(1.48,0,2.04),(2.09,0,1.92),head)
tail=bone('Tail',(-1.76,0,1.85),(-2.13,0,.76),sp)
profile('Barrel',fur,[sp]*5+[blend(sp,neck,.45),neck],[(-2,0,1.5,.37,.47),(-1.76,0,1.52,.75,.8),(-1.23,0,1.68,.96,.89),(-.47,0,1.79,1.04,1.01),(.34,0,1.79,1.12,1.27),(.94,0,1.94,1,1.17),(1.39,0,2,.71,.88)],shape=ring(16))
path('Tail tuft',shade,tail,[(-1.78,0,1.88,.14),(-2.14,0,1.5,.082),(-2.2,0,1,.14),(-2.12,0,.73,.025)])
profile('Skull',fur,head,[(.92,0,2.43,.63,.69),(1.32,0,2.52,.89,.9),(1.76,0,2.64,.92,.743),(2.12,0,2.62,.75,.62),(2.37,0,2.52,.46,.43)],shape=ring(16))
profile('Mandible',fur,jaw,[(1.27,0,1.95,.35,.22),(1.74,0,1.76,.52,.23),(2.22,0,1.8,.38,.14)])
for n,m,w,z,r in [('Palate',ink,head,1.996,.075),('Lower gum',gum,jaw,1.91,.06),('Tongue',rose,jaw,1.944,.045)]:
 profile(n,m,w,[(1.43,0,z,.28,r),(1.88,0,z,.347,r),(2.15,0,z,.265,r*.77)],be=.012)
profile('Throat',ink,[head,blend(head,jaw,.5),jaw],[(2.01,0,2.13,.17,.245),(1.976,0,1.965,.125,.347),(1.964,0,1.84,.13,.247)],True)
tr=[(2.07,0,2.64,.43),(2.32,0,2.48,.465),(2.51,0,2.16,.43),(2.6,0,1.79,.385),(2.64,0,1.4,.33),(2.72,0,1.03,.28),(2.85,0,.69,.253),(3,0,.46,.263),(3.19,0,.435,.226)]
chain=[]
for i in range(4):
 chain.append(bone('Trunk.'+str(i+1),tr[i*2][:3],tr[i*2+2][:3],chain[-1] if i else head))
w=[head,chain[0],blend(*chain[:2],.5),chain[1],blend(*chain[1:3],.5),chain[2],blend(*chain[2:],.5),chain[3],chain[3]]
rows=[];weights=[]
for i,p in enumerate(tr):
 for k in ([0] if i in (0,8) else [-.054,0,.054]):
  q=V(p[:3]);u=(V(tr[min(i+1,8)][:3])-V(tr[max(i-1,0)][:3])).normalized()
  r=p[3]*(.955 if not k and i not in (0,8) else 1)
  rows.append([q+k*u+r*(V((0,1,0))*a+u.cross(V((0,1,0)))*c) for a,c in ring(12,.73)])
  weights.append(w[i])
loft('Ringed trunk',rows,light,weights,.012)
def plate(n,m,key,p,q,width,thick,normal):
 u=V(q)-V(p);v=u.normalized().cross(V(normal)).normalized();d=v.cross(u.normalized())
 return loft(n,[[V(p)+u*t+v*a*width*r+d*c*thick*h for a,c in ring(8,.6)] for t,r,h in [(0,.52,.55),(.3,1,1),(.76,.88,.94),(1,.14,.39)]],m,[key]*4,.032)
for s,l in [(-1,'.R'),(1,'.L')]:
 profile('Nostril'+l,shade,chain[3],[(3.178,s*.096,.438,.052,.091),(3.202,s*.096,.438,.044,.074)],be=.006)
 ear=bone('Ear'+l,(1.6,s*.72,3.06),(1.18,s*1.04,2.29),head)
 profile('Ear'+l,light,ear,[(1.23,s*1.15,2.29,.21,.12),(1.31,s*1.14,2.45,.32,.16),(1.49,s*.94,2.88,.32,.207),(1.57,s*.74,3.15,.21,.12)],True,ring(10,.65),.06)
 def disc(n,m,x,y,z,rx,rz,d):
  a=V((.81,-s*.586,0));v=V((.586,s*.81,0))
  loft(n+l,[[V((x,y*s,z))+v*t*d+a*i*rx*r+V((0,0,j*rz*r-i*.04*r)) for i,j in ring(16,.86)] for t,r in [(-1,.8),(0,1),(.75,.83),(1,.44)]],m,[head]*4,.005)
 disc('Eye rim',shade,2.04,.751,2.75,.217,.18,.076)
 disc('Eye',eye,2.063,.793,2.756,.171,.145,.061)
 disc('Glint',white,2.063,.873,2.807,.043,.043,.013)
 plate('Brow'+l,fur,head,(1.75,s*.81,3.02),(2.3,s*.61,2.84),.105,.087,(.5,s,0))
 tusk=[(1.92,.59,2.31,.194),(2.1,.81,2.12,.22),(2.22,1,1.77,.28),(2.35,1.14,1.37,.326),(2.54,1.23,1.15,.324),(2.76,1.27,1.065,.305),(2.98,1.28,1.075,.285),(3.16,1.27,1.13,.263),(3.4,1.23,1.31,.228),(3.56,1.15,1.57,.184),(3.61,1.04,1.86,.138),(3.56,.91,2.09,.087),(3.445,.69,2.29,.025)]
 o=path('Crescent'+l,milk,head,[(x+.25*max(0,x-2.55),s*(y+.35*min(1,max(0,x-2.15))),z+.16*max(0,x-3),r) for x,y,z,r in tusk],.019,14)
 o.data.materials.append(gem)
 for f in list(o.data.polygons)[2:]:
  if (f.index-2)//14 in (4,6):f.material_index=1
 for fore in (False,True):
  x=.69 if fore else -1.26;y=s*(.79 if fore else .68);a=.06 if fore else -.4
  k=('Front' if fore else 'Rear')+l
  top=bone('Upper'+k,(x,y,1.79),(x+a*.43,y,.93),sp)
  low=bone('Lower'+k,(x+a*.43,y,.93),(x+a,y,.39),top)
  foot=bone('Foot'+k,(x+a,y,.39),(x+a+.36,y,.12),low)
  profile('Leg '+k,fur,[low,low,blend(top,low,.55),top,top,top],[(x+a,y,.27,.383,.365),(x+a*.9,y,.59,.392,.38),(x+a*.43,y,.93,.43,.39),(x-.06,y,1.26,.493,.436),(x,y,1.74,.564,.46),(x,y*.86,2.16,.39,.361)],True)
  profile('Snowshoe '+k,snow,foot,[(x+a+.028,y,0,.495,.417),(x+a+.03,y,.105,.495,.417),(x+a,y,.395,.5,.438),(x+a-.03,y,.574,.427,.38)],True,ring(12,.63))
  for j in (-1,0,1):
   tx=x+a+.458-.084*abs(j)
   profile('Toe '+k,blue,foot,[(tx,y+j*.268,0,.188,.147),(tx,y+j*.268,.23,.173,.14),(tx-.05,y+j*.268,.324,.138,.11)],True,ring(8,.62),.02)
  plate('Cuff '+k,ice,foot,(x+a+.17,y+s*.32,.72),(x+a+.25,y+s*.419,.343),.248,.097,(.6,s,0))
 for i,(x,z,y,L) in enumerate([(-1.36,2.23,.455,.77),(-.9,2.52,.68,.89),(-.38,2.89,.73,1.1),(.26,3.04,.74,1.18),(.81,3.12,.72,1.11),(1.12,3.15,.68,.93)]):
  plate('Mantle'+l,snow if i%3 else blue,sp,(x,s*y,z),(x-.51+i*.061,s*(y+.43),z-L-.17),.424,.166,(0,s,.42))
  if i in (1,3):plate('Snow chip',ice,sp,(x-.18,s*(y+.444),z-L*.39),(x-.27,s*(y+.56),z-L*.64),.164,.075,(0,s,.3))
 for i in range(5):
  x=1.36-.59*i;z=3.28-.105*i-.038*i*i
  plate('Snow drift',snow if i%2 else ice,sp,(x,s*.05,z),(x-.88,s*.88,z-.46),.524,.17,(0,s*.65,1))
 plate('Temple',snow,head,(1.54,s*.22,3.38),(1.89,s*.97,3.002),.45,.17,(0,s,1))
profile('Snow ridge',snow,sp,[(-2.11,0,1.87,.28,.17),(-1.83,0,2.17,.6,.32),(-1.12,0,2.45,.81,.32),(-.24,0,2.72,.79,.36),(.58,0,2.98,.735,.313),(1.31,0,3.04,.65,.39)])
plate('Forelock',ice,head,(1.49,0,3.42),(2.46,0,2.849),.82,.204,(.58,0,1))
plate('Crown',snow,head,(1.51,0,3.548),(2.16,0,3.296),.375,.135,(.51,0,1))

arm=b.data.armatures.new('Tuskberg locomotion');rig=b.data.objects.new('Tuskberg',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']=17;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.59'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)

for f,label,tilt,curl,gape in [(1,'Rest',0,0,0),(12,'Brace',3,-6,0),(25,'Trumpet',-10,-39,1),(36,'Impact',4,-12,.4),(46,'Recover',0,0,0),(61,'Greet',-5,-13,.12),(73,'Settle',0,0,0),(85,'Stride',3,-6,0),(97,'Pass',0,0,0),(109,'Stride B',3,-6,0),(121,'Idle',0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(gape);rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,tilt*.7,f);rot(neck,tilt*.3,f);rot(tail,-tilt,f)
 for i,k in enumerate(chain):rot(k,curl*(.7 if i==0 else 1),f)
 for side,l in [(-1,'.R'),(1,'.L')]:
  rot('Ear'+l,-tilt*side,f,(1,0,0))
  for name in ['Front','Rear']:
   k=name+l;step=1 if (f==85 and side<0 or f==109 and side>0)==(name=='Front') and f in (85,109) else 0
   rot('Upper'+k,-23*step,f);rot('Lower'+k,28*step,f);rot('Foot'+k,-5*step,f)
sc.frame_set(1)
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.86,.89,1.04);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=False;floor.location.z=-.002
paper=paint('Sweep','F3F7FF',.3,1.13);floor.data.materials.append(paper)
for loc,power,size,color in [((4,-5,10),960,5,(1,.86,.78)),((-6,-4,7),450,5,(.69,.8,1)),((8,3,4),430,5,(1,.87,.76)),((-3,4,10),1300,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.24
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=5
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(18,-24,1.5);center=(.85,0,1.8)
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
sc.frame_set(1);view(hero,7.33,center)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(-4+x/S,y/S,(z)/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True

b.ops.wm.save_as_mainfile(filepath=str(out/'Tuskberg.blend'))
if '--scene' in sys.argv:sys.exit(0)

if '--mouth' in sys.argv:
 floor.hide_render=True
 render('Bite',25,(23,-9,-4),5.9,(2.54,0,2.45))
 sys.exit()
render('Reference',1,hero,7.33,center)
if '--quick' in sys.argv:sys.exit()
render('Side',1,(0,-25,1),6.9,center)
render('Front',1,(25,0,1),5.8,(0,0,1.8))
render('Rear',1,(-25,0,1),5.8,(0,0,1.8))
render('Closed',1,hero,4,(2.31,0,2.3))
floor.hide_render=True
render('Bite',25,(23,-9,-4),5.9,(2.54,0,2.45))
floor.hide_render=False
render('Combat',12,hero,7.33,center)
render('Stride',85,hero,7.33,center)
render('Icon',1,hero,7.33,center,(152,114))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-24,1),9,(0,0,2.54))
