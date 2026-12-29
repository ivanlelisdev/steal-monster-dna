import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.362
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
def scale(a):return V((a[0]*.866,a[1]*.926,a[2]))*S
bones={};meshes=[]
def bone(n,a,c,parent=None):bones[n]=(scale(a),scale(c),parent);return n
def blend(a,c,t):return {a:1-t,c:t}
def loft(n,rows,m,weights,bev=.036):
 N=len(rows[0]);L=len(rows);assert len(weights)==L
 fs=[tuple(range(N)),tuple(range((L-1)*N,L*N))]
 for i in range(L-1):
  for j in range(N):
   q=i*N+j;r=i*N+(j+1)%N;fs.append((q,r,r+N,q+N))
 me=b.data.meshes.new(n);me.from_pydata([scale(p) for row in rows for p in row],[],fs);me.update()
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

fur=paint('Chestnut','583535',.81)
shade=paint('Undercoat','392936',.88)
light=paint('Copper','6E4037',.73)
snow=paint('Glacial mantle','D2D6F4',.59)
ice=paint('Frost edges','DBDFFF',.51)
blue=paint('Blue shadow','B8B9DC',.6)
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
def panel(n,m,w,verts,y,d,be=.025):
 return loft(n,[[(x,h,z) for x,z in verts] for h in [y,d]],m,[w,w],be)
def disc(n,m,w,x,y,z,r,d,N=10):
 return panel(n,m,w,[(x+r*a,z+r*c) for a,c in ring(N,1)],y,d,.013)
def rect(x,z,w,h,k=0):
 return [(x+a*w+k*c,z+h*c) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
red=paint('Reactor red','FF2904',.24,.88)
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
tr=[(2.07,0,2.553,.396),(2.28,0,2.334,.394),(2.435,0,2.107,.364),(2.478,0,1.835,.338),(2.489,0,1.585,.316),(2.49,0,1.34,.281),(2.562,0,1.091,.276),(2.722,0,.813,.255),(2.986,0,.637,.224)]
chain=[]
for i in range(4):
 chain.append(bone('Trunk.'+str(i+1),tr[i*2][:3],tr[i*2+2][:3],chain[-1] if i else head))
w=[head,chain[0],blend(*chain[:2],.5),chain[1],blend(*chain[1:3],.5),chain[2],blend(*chain[2:],.5),chain[3],chain[3]]
rows=[];weights=[]
for i,p in enumerate(tr):
 for k in ([0] if i in (0,8) else [-.054,0,.054]):
  q=V(p[:3]);u=(V(tr[min(i+1,8)][:3])-V(tr[max(i-1,0)][:3])).normalized()
  r=.839*p[3]*(.918 if not k and i not in (0,8) else 1)
  rows.append([q+k*u+r*(V((0,1,0))*a+u.cross(V((0,1,0)))*c) for a,c in ring(10,.57)])
  weights.append(w[i])
loft('Ringed trunk',rows,fur,weights,.009)
for i,key in enumerate(chain):
 a=V(tr[i*2][:3]);c=V(tr[i*2+2][:3]);r=tr[i*2+1][3]
 def collar(n,m,seq):
  return path(n+str(i),m,key,[(*(a.lerp(c,t)),r*f) for t,f in seq],.017,10)
 collar('Conduit ',oxide,[(-.036,1.094),(.09,1.104),(.32,1.092)])
 collar('Hot seam ',lamp,[(-.019,1.138),(.281,1.106)])
 collar('Trunk plate ',iron,[(.275,1.179),(.352,1.246),(.805,1.19),(.941,1.157)])
profile('Nose ferrule',iron,chain[3],[(2.861,0,.643,.24,.247),(2.987,0,.621,.276,.285),(3.159,0,.654,.242,.244)],shape=ring(8,.48),be=.046)
def plate(n,m,key,p,q,width,thick,normal):
 u=V(q)-V(p);v=u.normalized().cross(V(normal)).normalized();d=v.cross(u.normalized())
 return loft(n,[[V(p)+u*t+v*a*width*r+d*c*thick*h for a,c in ring(8,.6)] for t,r,h in [(0,.52,.55),(.3,1,1),(.76,.88,.94),(1,.14,.39)]],m,[key]*4,.032)
for s,l in [(-1,'.R'),(1,'.L')]:
 profile('Nostril'+l,ink,chain[3],[(3.142,s*.097,.707,.054,.067),(3.169,s*.097,.712,.052,.061)],be=.006)
 ear=bone('Ear'+l,(1.6,s*.72,3.06),(1.18,s*1.04,2.29),head)
 profile('Ear'+l,light,ear,[(1.279,s*1.134,2.389,.205,.116),(1.39,s*1.13,2.533,.285,.16),(1.49,s*1.095,2.88,.293,.207),(1.57,s*.74,3.15,.21,.12)],True,ring(10,.65),.06)
 def disc(n,m,x,y,z,rx,rz,d):
  a=V((.81,-s*.586,0));v=V((.586,s*.81,0))
  loft(n+l,[[V((x,y*s,z))+v*t*d+a*i*rx*r+V((0,0,j*rz*r-i*.04*r)) for i,j in ring(16,.86)] for t,r in [(-1,.8),(0,1),(.75,.83),(1,.44)]],m,[head]*4,.005)
 disc('Eye rim',ink,2.026,.756,2.737,.183,.151,.071)
 disc('Iris',red,2.065,.804,2.715,.101,.086,.052)
 disc('Fire',lamp,2.105,.844,2.728,.049,.041,.019)
 disc('Glint',white,2.097,.867,2.761,.024,.026,.008)
 plate('Brow'+l,iron,head,(1.702,s*.821,3.076),(2.336,s*.634,2.736),.157,.159,(.6,s,0))
 panel('Ear recess'+l,shade,ear,[(1.51,2.966),(1.712,2.853),(1.513,2.482),(1.349,2.536),(1.312,2.705)],1.135*s,1.293*s,.036)
 plate('Ear ember'+l,lamp,ear,(1.575,s*1.29,2.896),(1.401,s*1.312,2.548),.087,.038,(.15,s,0))
 tusk=[(1.917,.665,2.446,.176),(2.009,.844,2.264,.226),(2.033,1.047,1.951,.236),(2.049,1.333,1.646,.266),(2.117,1.498,1.388,.266),(2.228,1.537,1.214,.259),(2.416,1.533,1.146,.251),(2.636,1.473,1.181,.218),(2.797,1.489,1.316,.182),(2.948,1.455,1.605,.166),(2.929,1.385,2.055,.165),(2.842,1.29,2.442,.123),(2.659,1.16,2.702,.082),(2.493,1.072,2.806,.036)]
 if s<0:
  tusk=tusk[:8]+[(2.847,1.359,1.339,.182),(2.977,1.22,1.551,.148),(3.009,1.148,1.816,.095),(2.958,.991,2.021,.026)]
 path('Crescent'+l,milk,head,[(x,s*y,z,r) for x,y,z,r in tusk],.018,14)
 if s<0:
  path('Tusk cuff'+l,steel,head,[(2.033,s*1.087,1.908,.333),(2.056,s*1.321,1.704,.347),(2.134,s*1.498,1.348,.335)],.037,8)
 else:
  path('Tusk cuff'+l,steel,head,[(2.918,1.459,1.502,.23),(2.954,1.439,1.744,.249),(2.929,1.38,2.107,.209)],.032,8)
 def badge(n,key,x,y,z,w,h,skew=0):
  for i,(m,dx,dy) in enumerate([(iron,1,.089),(oxide,.77,.123),(lamp,.592,.14),(flare,.356,.146)]):
   panel(n+l,m,key,rect(x,z,w*dx,h*dx,skew*dx),s*(y-.072 if i==0 else y),s*(y+dy),.026 if i<2 else .012)
 start=len(meshes)
 if s<0:
  badge('Tusk reactor',head,2.078,1.661,1.662,.285,.374)
  anchor=scale((2.096,s*1.311,1.61));turn=.845
 else:
  badge('Tusk reactor',head,2.946,1.618,1.789,.183,.263,-.024)
  anchor=scale((2.946,1.432,1.789));turn=-2.125
 for ob in meshes[start:]:
  for v in ob.data.vertices:v.co=anchor+Quaternion((0,0,1),turn)@(v.co-anchor)
 for fore in (False,True):
  x=.628 if fore else -1.218;y=s*(.925 if fore else .74);a=.074 if fore else -.158
  k=('Front' if fore else 'Rear')+l
  top=bone('Upper'+k,(x,y,1.79),(x+a*.43,y,.93),sp)
  low=bone('Lower'+k,(x+a*.43,y,.93),(x+a,y,.39),top)
  foot=bone('Foot'+k,(x+a,y,.39),(x+a+.36,y,.12),low)
  profile('Leg '+k,fur,[low,low,blend(top,low,.55),top,top,top],[(x+a,y,.27,.52,.428),(x+a*.9,y,.59,.537,.443),(x+a*.43,y,.93,.563,.44),(x-.06,y,1.26,.602,.483),(x,y,1.74,.623,.49),(x,y*.86,2.16,.39,.361)],True)
  def boot(name,mat,seq):
   return profile(name+k,mat,foot,[(x+a+u,y+s*v,h,r,d) for u,v,h,r,d in seq],True,ring(8,.34),.024)
  boot('Snowshoe ',dark,[(0,0,0,.553,.472),(0,0,.115,.556,.46),(0,0,.395,.495,.418)])
  for j in [-1,0,1]:
   boot('Digit ',iron if j else steel,[(.441-abs(j)*.048,j*.343,0,.228,.182),(.446-abs(j)*.048,j*.343,.083,.218,.16),(.401-abs(j)*.043,j*.301,.372,.179,.145)])
  profile('Ankle seal '+k,oxide,low,[(x+a,y,.315,.536,.469),(x+a*.91,y,.51,.525,.47)],True,ring(10,.48))
  profile('Ankle light '+k,lamp,low,[(x+a,y,.367,.546,.48),(x+a*.93,y,.482,.536,.479)],True,ring(10,.48))
  profile('Greave '+k,iron,low,[(x+a,y,.48,.604,.509),(x+a*.927,y,.55,.604,.521),(x+a*.671,y,.862,.52,.469)],True,ring(10,.48))
  discBolt=panel('Stud '+k,steel,low,[(x+a*.76+.14+.06*u,.683+.065*v) for u,v in ring(8)],y+s*.432,y+s*.497,.015)
 # Rear flank shield
 panel('Backing'+l,dark,sp,rect(-1.026,1.586,.662,.491,.114),s*.851,s*1.339,.073)
 panel('Shield'+l,iron,sp,rect(-1.026,1.586,.642,.478,.114),s*1.264,s*1.451,.054)
 panel('Inset'+l,black,sp,rect(-1.026,1.586,.523,.364,.087),s*1.422,s*1.465,.014)
 for j in [-1,1]:
  panel('Hazard'+l,gold,sp,rect(-1.026+j*.218,1.586,.108,.355,.18),s*1.453,s*1.482,.008)
 panel('Power pack'+l,iron,sp,rect(-1.049,2.812,.516,.368,.189),s*.473,s*1.071,.049)
 badge('Furnace',sp,-1.049,1.035,2.812,.448,.29,.146)
 for i,(x,z,y,L) in enumerate([(-1.551,2.2,1.071,.966),(-1.17,2.347,1.23,.56),(-.735,2.514,1.248,.616),(-.32,2.898,1.317,1.129),(.208,2.971,1.389,1.268),(.784,3.138,1.346,1.384),(1.221,3.188,1.167,1.849)]):
  dx=-.597+.081*i
  seq=[(x+dx*t,s*(y-d),z-L*t,r*.393,h) for t,d,r,h in [(0,.55,.67,.172),(.294,.101,1,.23),(.54,-.048,.928,.161),(.751,-.123,.662,.14),(1,-.185,.036,.023)]]
  profile('Mantle'+l,snow if i%3 else blue,sp,seq,True,ring(10,.82),.025)
 for i in range(4):
  x=1.197-.529*i;z=3.302-.115*i-.058*i*i
  plate('Swept crest',snow,sp,(x,s*.32,z),(x-.962,s*1.373,z-.51),.428,.157,(0,s,.72))
 for xx in [.37,.824,1.279]:
  plate('Apron',blue,sp,(xx,s*1.065,2.217),(xx-.164,s*1.473,1.055+.124*abs(xx-.711)),.341,.184,(0,s,.3))
 for j in range(4):
  x=-1.08+.471*j
  plate('Skirt',shade,sp,(x,s*.91,1.577),(x-.203,s*1.069,.806-.066*(j%2)),.321,.151,(0,s,0))
 plate('Temple',snow,head,(1.54,s*.22,3.42),(1.885,s*.97,3.002),.45,.17,(0,s,1))
profile('Mantle lining',blue,sp,[(-2.08,0,1.83,.43,.173),(-1.84,0,1.949,.92,.271),(-1.55,0,2.02,1.184,.342),(-1.15,0,2.208,1.21,.361),(-.56,0,2.362,1.258,.414),(.12,0,2.531,1.258,.466),(.648,0,2.689,1.142,.418),(.99,0,2.727,.89,.373)],shape=ring(16,.68))
profile('Snow ridge',snow,sp,[(-2.11,0,1.87,.28,.17),(-1.83,0,2.17,.6,.32),(-1.12,0,2.45,.81,.32),(-.24,0,2.72,.79,.36),(.58,0,2.98,.735,.313),(1.31,0,3.04,.65,.39)])
plate('Forelock',ice,head,(1.49,0,3.42),(2.427,0,2.976),.737,.181,(.58,0,1))
for s in [-1,1]:
 plate("Brow snow",snow,head,(1.497,s*.155,3.482),(2.285,s*.685,2.993),.381,.187,(.5,s*.4,1))
 plate('Fringe',ice,head,(1.711,s*.172,3.501),(1.57,s*1.147,3.141),.362,.172,(0,s*.5,1))
 plate('Overcoat',snow,sp,(.97,s*.741,3.263),(-.171,s*1.438,2.708),.362,.155,(0,s,.67))
for j in [-1,0,1]:
 plate('Crest',snow if j else ice,head,(1.793,j*.324,3.273),(.758,j*.527,3.923-.081*abs(j)),.252,.11,(0,0,1))
arm=b.data.armatures.new('Tectonus locomotion');rig=b.data.objects.new('Tectonus',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['parents']='17 + 29';rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.59'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)

for f,label,tilt,curl,gape in [(1,'Rest',0,0,0),(12,'Brace',3,-6,0),(25,'Trumpet',-10,-32,1),(36,'Impact',4,-12,.4),(46,'Recover',0,0,0),(61,'Greet',-5,-13,.12),(73,'Settle',0,0,0),(85,'Stride',3,-6,0),(97,'Pass',0,0,0),(109,'Stride B',3,-6,0),(121,'Idle',0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(gape);rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,tilt*.7,f);rot(neck,tilt*.3,f);rot(tail,-tilt,f)
 for i,k in enumerate(chain):rot(k,curl*(.7 if i==0 else 1),f)
 for side,l in [(-1,'.R'),(1,'.L')]:
  rot('Ear'+l,-tilt*side,f,(1,0,0))
  for name in ['Front','Rear']:
   k=name+l;step=1 if (f==85 and side<0 or f==109 and side>0)==(name=='Front') and f in (85,109) else 0
   swing=(1 if name=='Rear' else -1)*step
   rot('Upper'+k,19*swing,f);rot('Lower'+k,-23*swing,f);rot('Foot'+k,4*swing,f)
sc.frame_set(1)
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.62,.62,.79);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=False;floor.location.z=-.002
paper=paint('Sweep','F3F7FF',.3,.15);floor.data.materials.append(paper);floor.is_shadow_catcher=True
for loc,power,size,color in [((5,-6,8),1070,4,(1,.86,.78)),((-6,-4,7),450,5,(.69,.8,1)),((6,2,3),393,3,(1,.87,.76)),((-3,4,8),825,3,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.24
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 if n!='Reference':floor.hide_render=True
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=6 if n=='Reference' else 3
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(22,-24,2.93);center=(.401,0,1.872)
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
sc.frame_set(1);view(hero,6.055,center)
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

b.ops.wm.save_as_mainfile(filepath=str(out/'Tectonus.blend'))
if '--scene' in sys.argv:sys.exit(0)

if '--mouth' in sys.argv:
 floor.hide_render=True
 render('Bite',25,(23,-9,-4),5.82,(2.01,0,2.321))
 sys.exit()
render('Reference',1,hero,6.055,center)
if '--quick' in sys.argv:sys.exit()
render('Side',1,(0,-25,1),6.9,center)
render('Front',1,(25,0,1),5.8,(0,0,1.93))
render('Rear',1,(-25,0,1),5.8,(0,0,1.93))
render('Closed',1,hero,4.586,(1.73,0,2.19))
floor.hide_render=True
render('Bite',25,(23,-9,-4),5.82,(2.01,0,2.321))
floor.hide_render=False
render('Combat',12,hero,6.055,center)
render('Stride',85,hero,6.055,center)
render('Icon',1,hero,6.055,center,(152,114))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-24,1),9,(0,0,2.54))
