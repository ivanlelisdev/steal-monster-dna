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
profile('Barrel',fur,[sp]*5+[blend(sp,neck,.45),neck],[(-2,0,1.5,.37,.47),(-1.76,0,1.52,.75,.8),(-1.23,0,1.68,.96,.89),(-.47,0,1.63,1.04,1.12),(.34,0,1.79,1.12,1.27),(.94,0,1.94,1,1.17),(1.39,0,2,.71,.88)],shape=ring(16))
path('Tail tuft',shade,tail,[(-1.78,0,1.88,.14),(-2.14,0,1.5,.082),(-2.2,0,1,.14),(-2.12,0,.73,.025)])
profile('Skull',fur,head,[(.92,0,2.43,.63,.69),(1.32,0,2.52,.89,.9),(1.76,0,2.64,.92,.743),(2.12,0,2.62,.75,.62),(2.37,0,2.52,.46,.43)],shape=ring(16))
profile('Mandible',fur,jaw,[(1.27,0,1.95,.35,.22),(1.74,0,1.81,.52,.23),(2.22,0,1.851,.38,.154)])
for n,m,w,z,r in [('Palate',ink,head,1.996,.075),('Lower gum',gum,jaw,1.91,.06),('Tongue',rose,jaw,1.944,.045)]:
 profile(n,m,w,[(1.43,0,z,.28,r),(1.88,0,z,.347,r),(2.15,0,z,.265,r*.77)],be=.012)
profile('Throat',ink,[head,blend(head,jaw,.5),jaw],[(2.01,0,2.13,.17,.245),(1.976,0,1.965,.125,.347),(1.964,0,1.84,.13,.247)],True)
tr=[(2.07,0,2.64,.43),(2.32,0,2.48,.465),(2.51,0,2.16,.43),(2.6,0,1.79,.385),(2.64,0,1.4,.33),(2.72,0,1.03,.28),(2.83,0,.68,.27),(2.955,0,.314,.287),(3.17,0,.283,.241)]
tr=[(x-min(.225,max(0,(x-2.07)*.41)),y,z+.04,r*.954) for x,y,z,r in tr]
chain=[]
for i in range(4):
 chain.append(bone('Trunk.'+str(i+1),tr[i*2][:3],tr[i*2+2][:3],chain[-1] if i else head))
w=[head,chain[0],blend(*chain[:2],.5),chain[1],blend(*chain[1:3],.5),chain[2],blend(*chain[2:],.5),chain[3],chain[3]]
rows=[];weights=[]
for i,p in enumerate(tr):
 for k in ([0] if i in (0,8) else [-.054,0,.054]):
  q=V(p[:3]);u=(V(tr[min(i+1,8)][:3])-V(tr[max(i-1,0)][:3])).normalized()
  r=p[3]*(.918 if not k and i not in (0,8) else 1)
  rows.append([q+k*u+r*(V((0,1,0))*a+u.cross(V((0,1,0)))*c) for a,c in ring(10,.57)])
  weights.append(w[i])
loft('Ringed trunk',rows,light,weights,.012)
def plate(n,m,key,p,q,width,thick,normal):
 u=V(q)-V(p);v=u.normalized().cross(V(normal)).normalized();d=v.cross(u.normalized())
 return loft(n,[[V(p)+u*t+v*a*width*r+d*c*thick*h for a,c in ring(8,.6)] for t,r,h in [(0,.52,.55),(.3,1,1),(.76,.88,.94),(1,.14,.39)]],m,[key]*4,.032)
for s,l in [(-1,'.R'),(1,'.L')]:
 profile('Nostril'+l,shade,chain[3],[(2.926,s*.021,.30,.014,.144),(2.961,s*.021,.30,.012,.134)],be=.006)
 ear=bone('Ear'+l,(1.6,s*.72,3.06),(1.18,s*1.04,2.29),head)
 profile('Ear'+l,light,ear,[(1.218,s*1.114,2.389,.205,.116),(1.323,s*1.12,2.533,.285,.16),(1.49,s*1.004,2.88,.293,.207),(1.57,s*.74,3.15,.21,.12)],True,ring(10,.65),.06)
 def disc(n,m,x,y,z,rx,rz,d):
  a=V((.81,-s*.586,0));v=V((.586,s*.81,0))
  loft(n+l,[[V((x,y*s,z))+v*t*d+a*i*rx*r+V((0,0,j*rz*r-i*.04*r)) for i,j in ring(16,.86)] for t,r in [(-1,.8),(0,1),(.75,.83),(1,.44)]],m,[head]*4,.005)
 disc('Eye rim',shade,2.04,.751,2.75,.187,.17,.076)
 disc('Eye',eye,2.063,.793,2.756,.154,.142,.061)
 disc('Glint',white,2.063,.873,2.807,.041,.05,.008)
 plate('Brow'+l,fur,head,(1.75,s*.81,3.02),(2.3,s*.61,2.84),.105,.087,(.5,s,0))
 tusk=[(1.94,.56,2.35,.174),(2.055,.85,2.15,.218),(2.11,1.17,1.79,.257),(2.19,1.43,1.43,.309),(2.35,1.55,1.14,.334),(2.59,1.61,.942,.339),(2.84,1.61,.858,.328),(3.11,1.555,.87,.303),(3.37,1.49,.997,.282),(3.58,1.517,1.23,.245),(3.695,1.38,1.56,.207),(3.651,1.195,1.865,.159),(3.528,.96,2.167,.114),(3.352,.733,2.365,.087),(3.182,.492,2.398,.048)]
 o=path('Crescent'+l,milk,head,[(x-min(.273,max(0,(x-1.94)*.458)),s*(y*.966),z+.091*max(0,2-z),r) for x,y,z,r in tusk],.023,12)
 o.data.materials.append(gem)
 for f in list(o.data.polygons)[2:]:
  i,j=divmod(f.index-2,12)
  if i in (4,6) and j%6 in (1,2):f.material_index=1
 for fore in (False,True):
  x=.21 if fore else -1.36;y=s*(.925 if fore else .74);a=-.074 if fore else -.43
  k=('Front' if fore else 'Rear')+l
  top=bone('Upper'+k,(x,y,1.79),(x+a*.43,y,.93),sp)
  low=bone('Lower'+k,(x+a*.43,y,.93),(x+a,y,.39),top)
  foot=bone('Foot'+k,(x+a,y,.39),(x+a+.36,y,.12),low)
  profile('Leg '+k,fur,[low,low,blend(top,low,.55),top,top,top],[(x+a,y,.27,.52,.428),(x+a*.9,y,.59,.537,.443),(x+a*.43,y,.93,.563,.44),(x-.06,y,1.26,.602,.483),(x,y,1.74,.623,.49),(x,y*.86,2.16,.39,.361)],True)
  def boot(name,mat,seq):
   return profile(name+k,mat,foot,[(x+a+u,y+s*v,h,r,d) for u,v,h,r,d in seq],True,ring(8,.34),.024)
  boot('Snowshoe ',snow,[(0,0,0,.583,.48),(0,0,.38,.56,.466),(-.055,0,.524,.485,.426)])
  boot('Ice cap ',ice,[(.14,.154,.31,.49,.418),(.14,.154,.38,.49,.374),(.122,.113,.818,.324,.32)])
  for j in (-1,1):
   boot('Split toe ',blue,[(.54,j*.19,0,.082,.116),(.54,j*.19,.32,.062,.079)])
  boot('Side notch ',blue,[(-.12,.47,0,.083,.048),(-.12,.457,.309,.041,.036)])
  for j in (0,1):
   plate('Shag '+k,light if j==0 else fur,top,(x-.19+j*.31,y+s*.366,1.43-j*.13),(x+a*.64-.285+j*.434,y+s*.39,.74-j*.17),.206,.079,(0,s,.1))
 for i,(x,z,y,L) in enumerate([(-1.467,2.135,1.234,.997),(-1.008,2.41,1.353,1.17),(-.477,2.68,1.303,1.41),(.206,2.93,1.392,1.403),(.863,3.08,1.319,1.533)]):
  dx=-.321+.076*i
  seq=[(x+dx*t,s*(y-d),z-L*t,r*(.311 if i<2 else .383),h) for t,d,r,h in [(0,.72,.7,.213),(.31,.073,.99,.235),(.59,0,.99,.147),(.795,-.033,.891,.128),(1,-.03,.034,.062)]]
  profile('Mantle'+l,snow if i in [2,3,4] else blue,sp,seq,True,ring(8,.52),.034)
  if i in (2,3):
   profile('Ice tablet'+l,ice,sp,[(x+dx*t,s*(y+d),z-L*t,.158,.065) for t,d in [(.678,.216),(.644,.213),(.45,.154)]],True,ring(8,.24),.024)
 for i in range(4):
  x=.82-.613*i;z=3.32-.127*i-.049*i*i
  y=[1.412,1.518,1.415,1.448][i]
  profile('Snow drift',snow,sp,[(x-.48*t,s*y*d,z-t*.624,r*.443,.115) for t,d,r in [(0,0,.704),(.135,.45,.99),(.42,.8,.98),(.914,.979,.785),(1,1,.7)]],True,ring(8,.46),.031)
 plate('Temple',snow,head,(1.54,s*.22,3.42),(1.885,s*1.01,2.968),.45,.17,(0,s,1))
profile('Mantle lining',blue,sp,[(-2.08,0,1.83,.43,.173),(-1.84,0,1.949,.92,.271),(-1.55,0,2.02,1.184,.342),(-1.15,0,2.208,1.21,.361),(-.56,0,2.362,1.258,.414),(.12,0,2.531,1.258,.466),(.648,0,2.689,1.142,.418),(.99,0,2.727,.89,.373)],shape=ring(16,.68))
profile('Snow ridge',snow,sp,[(-2.11,0,1.87,.28,.17),(-1.83,0,2.17,.6,.32),(-1.12,0,2.45,.81,.32),(-.24,0,2.72,.79,.36),(.58,0,2.98,.735,.313),(1.31,0,3.04,.65,.39)])
plate('Forelock',ice,head,(1.49,0,3.42),(2.46,0,2.849),.82,.204,(.58,0,1))
for s in [-1,1]:
 plate("Brow snow",snow,head,(1.497,s*.155,3.482),(2.197,s*.719,2.985),.395,.155,(.5,s*.4,1))
plate('Crown',snow,head,(1.7,0,3.602),(2.26,0,3.318),.299,.102,(.51,0,1))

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
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.65,.69,.86);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=False;floor.location.z=-.002
paper=paint('Sweep','F3F7FF',.3,.15);floor.data.materials.append(paper);floor.is_shadow_catcher=True
for loc,power,size,color in [((4,-5,10),1310,5,(1,.86,.78)),((-6,-4,7),450,5,(.69,.8,1)),((8,3,4),430,5,(1,.87,.76)),((-3,4,10),1300,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.24
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 if n not in ('Reference','Combat','Scale'):floor.hide_render=True
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=6 if n=='Reference' else 3
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(18,-24,1.5);center=(.71,0,1.81)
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
