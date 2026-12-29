import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.293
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
snow,fur,shade,blue,deep,sky,gem,ink,ivory,gum,pink,light=[paint(*x) for x in [('Snow','F6F7FF'),('Rime','BDD2F3'),('Shadows','758BB6'),('Glacial blue','327DD1',.44),('Indigo','214981'),('Frost','69C7FF',.36),('Aurora','27E6FF',.22,.65),('Night','101329',.24),('Saber','FFE3BC',.42),('Palate','461026'),('Tongue','EE5662'),('Glint','FFFFFF',.19,.6)]]
body=bone('Spine',(-1,0,1.54),(.68,0,1.85),root)
neck=bone('Neck',(.68,0,1.85),(1.49,0,2.62),body)
head=bone('Head',(1.49,0,2.62),(2.62,0,2.79),neck)
jaw=bone('Jaw',(1.83,0,2.559),(2.735,0,2.57),head)
def tuft(n,m,k,a,c,w,d,normal=(0,0,1)):
 a=V(a);v=V(c)-a;u=v.cross(V(normal)).normalized();h=u.cross(v.normalized())
 return loft(n,[[a+v*t+u*x*w*r+h*d*(z*r+.32*sin(pi*t)) for x,z in [(1,0),(.68,.61),(0,1),(-.71,.6),(-1,0),(-.54,-.59),(.47,-.58)]] for t,r in [(0,.64),(.29,1),(.64,.72),(.975,.126),(1,.033)]],m,[k]*5,.019)
def band(o,m,segments,N):
 o.data.materials.append(m)
 for i,p in enumerate(o.data.polygons):
  if i>=2 and (i-2)//N in segments:p.material_index=len(o.data.materials)-1
barrel=profile('Torso',fur,body,[(x,0,z,w,h) for x,z,w,h in [(-1.69,1.67,.27,.36),(-1.46,1.71,.527,.63),(-1,1.744,.621,.726),(-.73,1.78,.59,.72),(-.39,1.81,.57,.729),(-.19,1.824,.59,.76),(.14,1.86,.66,.834),(.38,1.87,.708,.867),(.91,1.875,.764,.94),(1.285,1.926,.639,.744),(1.49,2,.392,.403)]],shape=ring(16,.96))
band(barrel,blue,[4,6,8],16)
for face in barrel.data.polygons:
 if face.center.z<1.71*S:face.material_index=0
path('Mantle',blue,[body,blend(body,neck,.48),neck,neck],[(.55,0,1.866,.681),(.977,0,2.21,.799),(1.377,0,2.49,.736),(1.684,0,2.634,.663)],.047,14)
profile('Cranium',snow,head,[(1.092,0,2.69,.463,.525),(1.43,0,2.746,.771,.744),(1.862,0,2.776,.829,.733),(2.19,0,2.782,.713,.624),(2.489,0,2.806,.477,.414),(2.65,0,2.817,.275,.226)],shape=ring(16,.88))
for j in range(3):
 tuft('Crest',sky if j==1 else blue,neck,(1.59-.28*j,0,3.12-.18*j),(.765-.32*j,0,3.793-.37*j),.298,.191)
tail=body
chain=[]
for j,(a,c) in enumerate(zip([(-1.33,1.783),(-2.33,2.18),(-3.32,1.83)],[(-2.33,2.18),(-3.32,1.83),(-4.02,2.13)])):
 tail=bone(['Tail','TailMid','TailTip'][j],(a[0],0,a[1]),(c[0],0,c[1]),tail);chain.append(tail)
a,c,e=chain
plume=path('Ringtail',blue,[a,a,a,blend(a,c,.5),c,c,blend(c,e,.7),e,e,e,e],[(-1.31,0,1.78,.207),(-1.87,0,2.03,.202),(-2.117,0,2.147,.217),(-2.38,0,2.17,.224),(-2.686,0,2.08,.245),(-2.963,0,1.935,.258),(-3.29,0,1.81,.29),(-3.59,0,1.788,.326),(-3.894,0,1.955,.29),(-3.991,0,2.114,.197),(-4.018,0,2.213,.043)],.023,10)
band(plume,deep,[2,4,6],10);band(plume,shade,[3,5],10)
tuft('Tail fin',sky,e,(-3.923,0,1.996),(-3.19,0,2.569),.184,.217)
for s,l in [(-1,'.R'),(1,'.L')]:
 ear=bone('Ear'+l,(1.657,s*.562,3.125),(1.054,s*.926,3.575),head)
 tuft('Ear',fur,ear,(1.791,s*.49,3.114),(.977,s*1.013,3.631),.331,.23,(.4,s,.12))
 tuft('Inner ear',shade,ear,(1.854,s*.724,3.19),(1.136,s*1.079,3.537),.195,.14,(.4,s,.12))
 tuft('Temple stripe',blue,head,(2.295,s*.642,2.698),(1.378,s*.946,2.908),.15,.141,(0,s,0))
 tuft('Whisker sweep',snow,head,(2.006,s*.625,2.655),(.929,s*.977,2.928),.274,.217,(0,s,0))
 tuft('Jowl',snow,head,(1.918,s*.589,2.625),(1.258,s*.979,2.094),.235,.173,(0,s,0))
 tuft('Ruff',snow,neck,(1.851,s*.371,2.564),(1.414,s*.692,1.554),.318,.222,(1,s,.1))
 tuft('Bib',snow,neck,(1.87,s*.185,2.485),(1.729,s*.209,1.69),.221,.186,(1,0,0))
 tuft('Nape',sky,neck,(1.31,s*.4,2.927),(.416,s*.534,3.257),.238,.16)
 def eye(n,m,x,z,r,h,d,outline=ring(14,1)):
  rows=[]
  for off,k in [(d-.094,.86),(d,1),(d+.014,.889)]:
   rows.append([(x+a*r*k+.41*off,s*(.66-.74*(x+a*r*k-2.21)+off),z+b*h*k) for a,b in outline])
  loft(n,rows,m,[head]*3,.012)
 almond=[(-1,1),(-.36,.77),(.62,.282),(1,-.05),(.71,-.496),(.15,-.946),(-.461,-.938),(-.876,-.568),(-1,.13)]
 eye('Orbit',ink,2.193,2.958,.259,.227,.062,almond)
 eye('Iris',gem,2.175,2.955,.127,.127,.082)
 eye('Pupil',ink,2.211,2.982,.091,.105,.1)
 eye('Light',light,2.163,3.025,.032,.047,.125)
 eye('Pinlight',light,2.26,2.907,.014,.019,.127)
 path('Brow',blue,head,[(1.736,s*.706,3.404,.053),(1.954,s*.787,3.225,.119),(2.243,s*.658,3.123,.106),(2.508,s*.421,3.017,.047)],.022,9)
 tuft('Blaze',sky,head,(2.533,s*.246,3.108),(1.698,s*.24,3.627),.141,.115)
 profile('Whisker pad',snow,head,[(2.153,s*.23,2.66,.361,.203),(2.412,s*.269,2.72,.32,.223),(2.651,s*.241,2.746,.272,.206),(2.81,s*.179,2.729,.19,.157),(2.86,s*.087,2.724,.103,.092)],be=.022)
 saber=profile('Saber',ivory,head,[(x,s*y,z,w,d) for x,y,z,w,d in [(2.451,.442,2.712,.178,.151),(2.492,.47,2.546,.225,.161),(2.486,.491,2.309,.218,.154),(2.447,.501,2.029,.181,.124),(2.389,.502,1.804,.132,.092),(2.314,.494,1.604,.079,.051),(2.236,.482,1.471,.019,.018)]],True,ring(12,.93),.012)
 for f in saber.data.polygons:f.use_smooth=len(f.vertices)==4
 path('Incisor',ivory,head,[(2.725,s*.093,2.638,.065),(2.739,s*.093,2.481,.014)],.006)
profile('Nasal bridge',snow,head,[(2.135,0,2.915,.397,.309),(2.55,0,2.914,.321,.172),(2.811,0,2.862,.205,.128)])
profile('Nose',ink,head,[(2.684,0,2.887,.204,.136),(2.853,0,2.86,.248,.167),(2.929,0,2.856,.18,.116)],shape=[(-1,.61),(-.71,.96),(.71,.96),(1,.61),(.93,.29),(.18,-1),(-.18,-1),(-.93,.29)],be=.029)
profile('Palate',gum,head,[(2.01,0,2.518,.335,.082),(2.32,0,2.524,.36,.086),(2.701,0,2.552,.318,.051),(2.805,0,2.587,.161,.038)])
profile('Oral lining',gum,[head,blend(head,jaw,.38),blend(head,jaw,.72),jaw],[(2.364,0,2.591,.184,.286),(2.342,0,2.493,.149,.274),(2.328,0,2.434,.133,.238),(2.334,0,2.377,.143,.22)],True,be=.016)
profile('Throat',gum,[head,blend(head,jaw,.5),jaw],[(2.19,0,2.646,.22,.36),(2.186,0,2.459,.219,.335),(2.162,0,2.33,.172,.29)],True)
profile('Chin',snow,jaw,[(1.922,0,2.379,.332,.194),(2.22,0,2.342,.361,.18),(2.506,0,2.389,.294,.145),(2.718,0,2.449,.243,.132),(2.785,0,2.483,.125,.091)],be=.025)
profile('Gums',gum,jaw,[(2.12,0,2.482,.32,.073),(2.556,0,2.499,.287,.064),(2.749,0,2.544,.177,.019)])
profile('Tongue',pink,jaw,[(2.112,0,2.507,.169,.062),(2.372,0,2.573,.228,.082),(2.604,0,2.557,.162,.056),(2.662,0,2.538,.076,.031)])
for s,l in [(-1,'.R'),(1,'.L')]:
 for rear in (False,True):
  name=('Rear' if rear else 'Front')+l
  x=-1.132 if rear else .89
  y=s*.562
  up=bone('Upper'+name,(x,y,1.893),(x+(.263 if rear else -.291),y,1.103),body)
  low=bone('Lower'+name,bones[up][1]/S,(x+(-.247 if rear else .11),y,.339),up)
  px=x+(-.247 if rear else .11)
  foot=bone('Foot'+name,(px,y,.339),(px+.416,y,.16),low)
  if rear:
   profile('Haunch',fur,up,[(-1.138,y,2.333,.238,.152),(-1.193,y,2.024,.487,.338),(-1.106,y,1.56,.571,.423),(-.937,y,1.182,.482,.389),(-.89,y,1.018,.276,.266),(-.91,y,.967,.142,.15)],True,ring(12,.96))
   tuft('Flank stripe',blue,up,(-1.389,s*.691,2.21),(-1.166,s*1.027,1.444),.173,.11,(0,s,.3))
   tuft('Hip ice',sky,up,(-1.102,s*.918,1.676),(-.871,s*.954,1.346),.106,.063,(0,s,.3))
   path('Hock',fur,[blend(up,low,.45),low,low,low,blend(low,foot,.32)],[(-.92,y,1.176,.286),(-1.21,y,.969,.298),(-1.501,y,.806,.242),(-1.472,y,.571,.213),(px,y,.27,.234)],.028,12)
  else:
   profile('Shoulder',fur,up,[(.923,y,2.38,.187,.156),(.907,y,2.244,.384,.305),(.846,y,1.919,.458,.393),(.78,y,1.616,.431,.372),(.68,y,1.416,.388,.34),(.602,y,1.132,.315,.298),(.611,y,1.016,.203,.194)],True,ring(12,.886))
   band(meshes[-1],blue,[3],12)
   for j in range(2):panel('Glacial mark',sky,up,rect(.758+j*.117,1.907,.047,.083,.05),s*.92,s*.98,.014)
   path('Forearm',snow,[blend(up,low,.5),low,low,blend(low,foot,.25)],[(.592,y,1.21,.302),(.684,y,.963,.335),(.915,y,.616,.304),(px,y,.309,.311)],.039,12)
  w=.91 if rear else 1.18
  profile('Paw',fur if rear else snow,foot,[(px,y,.507,.212,.238*w),(px+.069,y,.393,.339,.371*w),(px+.077,y,.183,.386,.401*w),(px+.064,y,.053,.314,.337*w)],True,be=.031)
  for j in [-1,0,1]:
   tx=px+(.372-.073*abs(j))*w;ty=y+j*.246*w
   profile('Toe',snow if not rear else fur,foot,[(tx-.164,ty,.409,.162,.113*w),(tx-.024,ty,.31,.241,.157*w),(tx+.022,ty,.135,.246,.149*w),(tx+.027,ty,.036,.196,.126*w),(tx+.019,ty,0,.135,.091*w)],True,be=.021)
   if rear:
    profile('Heel pad',blue,foot,[(tx-.022,ty,.001,.139,.096),(tx-.022,ty,.035,.192,.12),(tx-.022,ty,.089,.221,.131),(tx-.022,ty,.128,.188,.115)],True,be=.012)
   if j or rear:
    profile('Claw',blue,foot,[(tx+.131,ty,.163,.116*w,.121),(tx+.218,ty,.158,.136*w,.143),(tx+.286,ty,.112,.103*w,.108),(tx+.322,ty,.074,.034,.042)],be=.014)
for o in meshes:
 key=o.vertex_groups[0].name
 if key.startswith('FootFront'):
  pivot=bones[key][0].copy();pivot.z=0
  for v in o.data.vertices:v.co=pivot+1.21*(v.co-pivot)
arm=b.data.armatures.new('Icefang locomotion');rig=b.data.objects.new('Icefang',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']=18;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.515'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,gape,nod in [(1,'Rest',0,0),(12,'Brace',.12,9),(25,'Pounce',.68,-4),(34,'Bite',1,5),(42,'Recoil',.22,-9),(51,'Greet',.09,-7),(61,'Settle',0,0),(71,'Step',0,1),(81,'Pass',0,0),(91,'Step B',0,1),(101,'Pass B',0,0),(111,'Watch',0,-2),(121,'Rest',0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=gape;rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,nod*.63+3 if f==25 else nod*.63,f);rot(neck,nod*.37,f)
 for j,n in enumerate(chain):rot(n,13*sin((f-1)*pi/30)*(1-j*.23),f,(0,0,1))
 for s,l in [(-1,'.R'),(1,'.L')]:
  rot('Ear'+l,s*nod,f,(0,0,1))
  for rear in [True,False]:
   n=('Rear' if rear else 'Front')+l
   swing=s*(1 if rear else -1)*(1 if f==71 else -1 if f==91 else 0)
   angles=(13*swing,-24*swing,11*swing)
   if f==25:
    angles=((29,16,77) if s<0 else (-7,39,78)) if rear else ((11,-77,95) if s<0 else (-43,10,64))
   for tag,v in zip(['Upper','Lower','Foot'],angles):rot(tag+n,v,f)
for curve in rig.animation_data.action.fcurves:
 for key in curve.keyframe_points:key.interpolation='LINEAR'
sc.frame_set(1)
graph=b.context.evaluated_depsgraph_get()
feet=[o for o in meshes if o.name.startswith(('Paw','Toe','Claw'))]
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
for loc,power,size,color in [((4,5,10),1250,5,(1,.86,.78)),((-6,-4,7),450,5,(.69,.8,1)),((8,3,4),430,5,(1,.87,.76)),((-3,-4,10),1420,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.33
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 floor.hide_render=False
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (720,540)
  sc.cycles.samples=5 if n=='Reference' else 3
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(15,-24,.75);center=(-.482,0,1.81)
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
sc.frame_set(1);view(hero,7.72,center)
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

b.ops.wm.save_as_mainfile(filepath=str(out/'Icefang.blend'))

render('Reference',25,hero,7.32,center)
if '--quick' in sys.argv:sys.exit()
for name,f,v,w,t in [('Neutral',1,hero,7.92,center),('Front',1,(25,0,1),5.7,(0,0,1.96)),('Side',1,(0,-25,1),7.8,center),('Rear',1,(-25,0,1),5.72,(0,0,1.96)),('Face',1,(19,-22,2),3.88,(1.979,0,2.61)),('Open',34,(21,-16,1),3.99,(2,0,2.49)),('Combat',12,(19,-19,2),7.36,center),('Icon',25,hero,7.32,center),('Scale',1,(0,-24,1),10.15,(-1.2,0,3.11))]:
 if name=='Scale':human.hide_viewport=False;human.hide_render=False
 render(name,f,v,w,t,(144,108) if name=='Icon' else (600,450))
