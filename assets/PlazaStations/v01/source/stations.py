import bpy as b, bmesh, os,sys,math
from math import sin,cos,pi,radians
from mathutils import Vector
from pathlib import Path
D=Path(__file__).resolve().parent
P=D.parent/'renders'; P.mkdir(exist_ok=True)
T=Path(os.environ['TEMP'])
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.use_denoising=True
s.view_settings.view_transform='Standard'
s.world=b.data.worlds.new('Day');s.world.color=(.31,.34,.4)
s.render.film_transparent=True
s.view_settings.exposure=-.25
M={}
for pair in 'navy:092450 blue:075eff ink:071123 white:fff9ef cyan:00c5dc lamp:23ffff gold:ffbf04 yellow:ffda00 wood:e48a2d dark:89421b red:fa163a steel:c5c4c5 iron:49444b plum:854373 violet:9953b8 sea:219784 petrol:0e4155 black:221f26 glass:45214d mint:52ffad pink:ef63ff teal:00eafa grey:8e939e'.split():
 name,h=pair.split(':');m=M[name]=b.data.materials.new(name);m.use_nodes=True
 q=m.node_tree.nodes['Principled BSDF'].inputs
 m.diffuse_color=q['Base Color'].default_value=(*[(v/255)**2.2 for v in bytes.fromhex(h)],1)
 q['Roughness'].default_value=.14 if name in ('glass','lamp','teal') else .49 if name in ('wood','red','white') else .31
 if name in ('navy','petrol','ink','black','blue'):q['Specular IOR Level'].default_value=.19
 if name in ('steel','iron','grey'):q['Metallic'].default_value=.65
 if name in ('lamp','teal','glass'):
  q['Emission Color'].default_value=m.diffuse_color;q['Emission Strength'].default_value={'lamp':1.4,'teal':.32,'glass':.16}[name]
font=b.data.fonts.load('C:/Windows/Fonts/ARLRDBD.TTF')
groups={};roots={};K=.011
def section(n):
 global col
 col=b.data.collections.new(key+' '+n);groups[key].children.link(col)
def start(n,x,w):
 global key,K,root
 key=n;K=5.32/w
 g=groups[n]=b.data.collections.new(n);s.collection.children.link(g)
 root=roots[n]=b.data.objects.new(n,None);g.objects.link(root);root.location.x=x
 section('Housing')
def put(o,name,m,x,z,y,r=0):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.name=key+' '+name;o.parent=root;o.location=(x*K,y*K,z*K);o.rotation_euler.y=radians(r)
 if m:o.data.materials.append(M[m])
 return o
def poly(n,verts,faces,m,x,z,y,e=0,r=0):
 a=b.data.meshes.new(n);a.from_pydata([(u*K,d*K,v*K) for u,v,d in verts],[],faces)
 bm=bmesh.new();bm.from_mesh(a);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(a);bm.free()
 o=put(b.data.objects.new(n,a),n,m,x,z,y,r)
 if e:
  mod=o.modifiers.new('Edge roll','BEVEL');mod.width=e*K;mod.segments=3;mod.harden_normals=True
  o.modifiers.new('Planar highlights','WEIGHTED_NORMAL')
 return o
def shape(n,pts,y,d,m,e=2,x=0,z=0,r=0):
 L=len(pts)
 return poly(n,[(u,v,t) for t in [-d/2,d/2] for u,v in pts],[tuple(range(L)),tuple(range(L,2*L))]+[(i,(i+1)%L,L+(i+1)%L,L+i) for i in range(L)],m,x,z,y,e,r)
def box(n,x,z,y,w,h,d,m,e=2,r=0):
 return shape(n,[(u*w/2,v*h/2) for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]],y,d,m,e,x,z,r)
def rod(n,x,z,y,a,h,m,r=0,front=False,N=48,e=1.6):
 b.ops.mesh.primitive_cylinder_add(vertices=N,radius=a*K,depth=h*K)
 o=put(b.context.object,n,m,x,z,y,r)
 if front:o.rotation_euler.x=pi/2
 for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
 if e:
  mod=o.modifiers.new('Fillet','BEVEL');mod.width=e*K;mod.segments=3;mod.harden_normals=True
 return o
def ball(n,x,z,y,a,h,d,m):
 b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24)
 o=put(b.context.object,n,m,x,z,y)
 for v in o.data.vertices:v.co=Vector((v.co.x*a*K,v.co.y*d*K,v.co.z*h*K))
 for p in o.data.polygons:p.use_smooth=True
 return o
def rim(n,x,z,y,w,h,R,t,d,m,e):
 def path(k):
  return [(cx*(w/2-R)+(R-k)*cos(i*pi/2+j*pi/48),cz*(h/2-R)+(R-k)*sin(i*pi/2+j*pi/48),v) for v in [-d/2,d/2] for i,(cx,cz) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for j in range(25)]
 vs=path(0)+path(t);L=100
 if w==h==2*R:
  L=96;vs=[(a*cos(i*pi/48),a*sin(i*pi/48),v) for a in [R,R-t] for v in [-d/2,d/2] for i in range(L)]
 return poly(n,vs,[(a*L+i,b*L+i,b*L+(i+1)%L,a*L+(i+1)%L) for a,b in [(0,1),(1,3),(3,2),(2,0)] for i in range(L)],m,x,z,y,e)
def label(txt,x,z,y,w,m,outline=False):
 a=b.data.curves.new(txt,'FONT');a.font=font;a.body=txt;a.align_x='CENTER';a.align_y='CENTER';a.extrude=.025;a.bevel_depth=.013;a.bevel_resolution=3;a.resolution_u=8
 o=put(b.data.objects.new(txt,a),'Lettering',m,x,z,y);o.rotation_euler.x=pi/2
 b.context.view_layer.update();o.scale=(w*K/o.dimensions.x,)*3
 if outline:
  c=a.copy();c.materials.clear();c.bevel_depth=.118;c.extrude=.052
  p=put(b.data.objects.new(txt,c),'Outline','ink',x,z-2,y+12);p.rotation_euler.x=pi/2;p.scale=o.scale
 return o
def base(w,h):
 box('Plinth',0,h/2,0,w,h,234,'navy',4)
 section('Interaction')
 box('Step foot',0,8,-148,129,16,72,'navy',2)
 box('Step',0,12,-155,133,24,76,'grey',4)
 box('Light',0,24,-155,108,2,51,'lamp',.8)
 box('Inset',0,25,-155,93,2,39,'cyan',.8)
 for o in list(col.objects)[1:]:
  o.rotation_euler.x=.32;o.location.z+=K*12;o.location.y+=K*(o.location.z/K-12)*-.23
 section('Body')
def vendor(x,z,run):
 section('Vendor')
 m='blue' if run else 'navy'
 box('Shirt',x,z+35,0,94,84,48,'white',10)
 for i in [-1,1]:
  box('Strap',x+i*32,z+35,-24,11,83,8,m,3)
  box('Sleeve',x+i*55,z+52,0,39,47,44,'white',6,-i*28)
  box('Hand',x+i*72,z+22,0,36,51,40,'yellow',8,-i*22)
  if not run:rod('Snap',x+i*32,z+54,-33,6,5,'blue',0,True)
 if not run:box('Apron',x,z+23,-26,98,62,10,m,4)
 rod('Neck',x,z+77,0,24,20,'yellow')
 rod('Head',x,z+105,0,35,58,'yellow',e=10)
 for i in [-1,1]:ball('Eye',x+9*i,z+110,-34,3.4,6,2,'black')
 shape('Smile',[(x+14*cos(t),z+104-12*sin(t)) for t in [j*pi/20 for j in range(2,19)]]+[(x+11*cos(t),z+104-8*sin(t)) for t in [j*pi/20 for j in range(18,1,-1)]],-35,2,'black',.6)
 ball('Cap',x,z+134,0,38,27,38,'cyan' if run else 'black')
 rod('Band',x,z+134,0,39,12,'blue' if run else 'red')
 ball('Visor',x,z+130,-21,43,5,38,'blue' if run else 'red')
 if run:
  box('Patch',x,z+142,-37,39,23,6,'white',3)
  box('Diamond',x,z+142,-41,12,12,3,'cyan',1,45)
def title(z,w,m):
 section('Sign');label(key.upper(),0,z,-42,w,m,True)
start('Trails',-16,519);base(519,23)
box('Front',0,81,-12,455,122,179,'navy',5)
box('Counter',0,150,-32,404,26,178,'white',5)
for i in [-1,1]:
 def panel(n,p,y,d,m):shape(n,[(i*x,z) for x,z in p],y,d,m,3)
 panel('Strut',[(181,33),(244,33),(244,148),(206,299),(143,299),(184,146)],0,196,'navy')
 panel('Inset',[(188,245),(218,231),(230,150),(193,179)],-99,6,'blue')
 panel('Rail',[(219,35),(199,35),(169,140),(190,140)],-104,6,'blue')
 box('Collar',i*187,278,0,72,29,205,'white',3)
 box('Foot',i*207,36,0,81,27,213,'white',4)
 for j in [-10,10]:
  shape('Arrow',[(x+i*146+j,z+91) for x,z in [(-10,-13),(1,-13),(13,0),(1,13),(-10,13),(2,0)]],-104,5,'white',1)
shape('Cowling',[(-253,336),(-228,302),(228,302),(253,336),(253,346),(-253,346)],0,248,'navy',4)
box('LED',0,317,-125,412,8,8,'lamp',3)
def slope(n,x,w,m,shift=0,dy=0):
 vs=[(x+i*w/2+(j+1)*shift/2,347+(u if shift else u*(1+(j+1)*3))+(j+1)*29+dy,j*124) for u in [-9,0] for j in [-1,1] for i in [-1,1]]
 poly(n,vs,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],m,0,0,0,1)
slope('Roof',0,506,'blue')
for x,w in [(58,51),(123,35)]:slope('Stripe',x,w,'white',86,1)
poly('Shoe seat',[(x,372+j*10 if not v else 385,j*44-6) for v in [0,1] for j in [-1,1] for x in [-88,101]],[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],'blue',0,0,0,1)
section('Sneaker')
with b.data.libraries.load(str(D/'Wing.blend')) as (src,dst):dst.objects=src.objects
for o in dst.objects:
 if o.type=='MESH':put(o,o.name,None,-2,385,0)
vendor(0,143,True);title(554,251,'yellow')
start('Leaderboard',-8,619)
for i in [-1,1]:
 box('Foot',i*257,23,0,104,46,105,'navy',5);box('Post',i*257,102,0,62,158,65,'navy',4)
box('Housing',0,295,0,625,325,54,'navy',24)
rim('Bezel',0,295,-30,619,320,24,17,22,'gold',4)
box('Screen',0,295,-29,588,290,6,'navy',2)
section('Preview')
for i,(name,value) in enumerate(zip(['AlexRBX','PixelHero','BuildQueen','TrailMaster','MutopiaFan'],['9.23','7.51','6.88','5.36','4.90'])):
 for x,txt,w,m in [(-220,'#'+str(i+1),43,'yellow' if i<3 else 'white'),(-138,name,18*len(name),'white'),(201,'$'+value+'M',126,'mint')]:
  o=label(txt,x,395-i*51,-35,w,m)
  if x==-138:o.data.align_x='LEFT'
title(508,471,'yellow')
start('Hybrids',0,460);base(460,45)
shape('Case',[(-180,44),(180,44),(180,208),(120,208),(105,232),(-106,232),(-124,208),(-180,208)],0,172,'iron',5)
for i in [-1,1]:
 shape('Guard',[(i*x,z) for x,z in [(134,45),(200,45),(200,151),(188,166),(156,166),(134,139)]],-42,121,'plum',4)
 rod('Hex',i*163,66,-105,11,9,'steel',0,True,6)
 a=i*29
 for t,R,L,m in [(0,35,30,'steel'),(34,28,56,'iron'),(66,45,21,'steel'),(113,38,80,'violet' if i<0 else 'sea'),(159,45,21,'steel'),(181,32,28,'black')]:
  rod('Reservoir',i*35+t*sin(radians(a)),229+t*cos(radians(a)),0,R,L,m,a)
 for j in range(18):
  u=31*cos(j*pi/9)
  rod('Grip',i*35+181*sin(radians(a))+u*cos(radians(a)),229+181*cos(radians(a))-u*sin(radians(a)),31*sin(j*pi/9),2,22,'iron',a,N=8,e=.4)
rod('Gauge stem',-127,219,-35,12,27,'black')
for R,y,m in [(33,-47,'black'),(29,-55,'steel'),(25,-60,'white'),(4,-67,'ink')]:rod('Gauge',-127,251,y,R,10,m,0,True)
for i in range(-4,5):
 a=i*pi/5
 box('Index',-127+21*sin(a),251+21*cos(a),-66,2,6,2,'black',.4,36*i)
box('Needle',-120,258,-68,3,22,2,'red',.6,45)
for i in [-1,1]:rod('Socket',i*35,237,0,35,25,'steel',i*6)
section('Hatch')
for R,t,y,d,m in [(109,35,-95,22,'black'),(104,36,-110,19,'steel'),(70,5,-117,6,'grey')]:rim('Porthole',0,145,y,R*2,R*2,R,t,d,m,2)
ball('Violet lens',0,145,-100,69,69,28,'glass')
for x,z in [(-62,85),(-62,205),(62,85),(62,205)]:rod('Washer',x,z,-120,14,4,'iron',0,True)
for i in [-1,1]:rod('Fastener seat',i*163,66,-103,13,3,'black',0,True)
for i in [-1,1]:
 for j in [-1,1]:rod('Bolt',i*62,145+j*60,-124,12,11,'steel',0,True,6)
box('Latch',76,145,-131,58,36,22,'steel',5)
rod('Hinge',105,145,-130,13,72,'grey')
for z in [116,174]:rod('Ferrule',105,z,-130,14,15,'steel')
pivot=put(b.data.objects.new('Axle',None),'Axle',None,105,145,-130)
for o in list(col.objects):
 if o!=pivot and not any(t in o.name for t in ['Ferrule','Hinge','Fastener seat']):
  o.parent=pivot;o.location-=pivot.location
title(500,252,'pink')
start('Fusion',8,430);base(430,45)
for i in [-1,1]:
 shape('Gusset',[(i*x,z) for x,z in [(42,44),(174,44),(148,184)]],10,103,'petrol',4)
rim('Reactor',0,231,0,390,390,195,60,93,'petrol',6)
rim('Bore',0,231,0,280,280,140,8,79,'navy',2)
for i in range(6):
 a=i*pi/3
 rod('Seat',167*sin(a),231+167*cos(a),-47,18,5,'black',0,True)
 rod('Bolt',167*sin(a),231+167*cos(a),-52,15,14,'steel',0,True,6)
 if i%2==0:
  for t,R,L,m in [(130,29,19,'steel'),(95,23,63,'teal'),(69,27,13,'steel'),(51,4,32,'lamp')]:
   rod('Emitter',t*sin(a),231+t*cos(a),0,R,L,m,i*60)
box('Keystone',0,415,0,71,46,97,'petrol',6)
ball('Plasma',0,231,0,42,42,42,'teal')
title(509,207,'teal')
start('Sell',16,473);base(473,43)
for j in range(4):box('Panel',0,56+j*26,0,398,26,182,'wood',2)
for i in [-1,1]:box('Post',i*195,216,0,34,354,173,'wood',3)
for i in [-1,1]:
 box('Rafter',195*i,406,0,32,20,214,'dark',2).rotation_euler.x=.239
 box('Rear support',195*i,404,75,32,48,23,'wood',2)
box('Counter',0,164,0,454,22,210,'cyan',3)
for j in range(9):
 x=(j-4)*52;m='red' if j%2==0 else 'white'
 vs=[(x+i*26,394+v+(t+1)*29,119*t) for v in [-12,0] for t in [-1,1] for i in [-1,1]]
 poly('Awning',vs,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],m,0,0,0,1)
 shape('Valance',[(-26,394),(26,394),(26,366),(16,356),(-16,356),(-26,366)],-113,13,m,1,x)
box('Register',103,201,-25,99,53,92,'grey',4)
box('Terminal',103,243,-22,71,37,41,'steel',5)
box('Display',103,243,-44,56,22,5,'black',2)
vendor(-39,176,False);title(514,148,'gold')

studio=b.data.collections.new('Stage');s.collection.children.link(studio)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
lights=[]
for x,y,z,p in [(1,-7,3,135),(-5,-6,10,520),(5,3,9,560)]:
 b.ops.object.light_add(type='AREA',location=(x,y,z));o=b.context.object;o.data.energy=p;o.data.size=4;lights.append((o,x));s.collection.objects.unlink(o);studio.objects.link(o)
b.ops.object.light_add(type='SUN',location=(-7,-5,12))
sun=b.context.object;sun.data.energy=1.05;sun.data.angle=.2;aim(sun,(0,0,0))
s.collection.objects.unlink(sun);studio.objects.link(sun)
b.ops.object.camera_add();c=s.camera=b.context.object;c.data.type='ORTHO';s.collection.objects.unlink(c);studio.objects.link(c)
def shoot(keys,n,target=2.9,span=7.6,angle=0,height=.085,res=440,ratio=1):
 for name,g in groups.items():g.hide_render=name not in keys
 x=sum(roots[i].location.x for i in keys)/len(keys)
 for o,u in lights:o.location.x=x+u;aim(o,(x,0,2));o.data.size=4 if len(keys)==1 else 10;o.data.energy={1:135,-5:520,5:560}[u]*(1 if len(keys)==1 else 1.25)
 c.location=(x+30*sin(angle),-30*cos(angle),target+30*height);aim(c,(x,0,target));c.data.ortho_scale=span
 s.render.resolution_x=res;s.render.resolution_y=int(res/ratio)
 s.render.filepath=str(P/(n+'.png'));b.ops.render.render(write_still=True)

c.data.clip_end=1500
if 'views' in sys.argv:
 for n in groups:
  for a,h,f in [(1.57,.02,'edge'),(2.45,.36,'rear'),(.62,.24,'turn'),(0,30,'top')]:
   shoot([n],n+f,3,8,a,h,236)
 sys.exit()

def frame(n):return {'Trails':(2.95,6.95),'Leaderboard':(2.32,5.75),'Hybrids':(3.08,7.1),'Fusion':(3.25,7.52),'Sell':(2.98,6.9)}[n]
if 'proof' in sys.argv:
 for n in groups:
  t,w=frame(n)
  for mode in ('clay','mask','proof'):
   if mode!='proof':
    m=b.data.materials.new(mode);m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.4,.4,.4,1)
    if mode=='mask':
     tree=m.node_tree;em=tree.nodes.new('ShaderNodeEmission');tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    s.view_layers[0].material_override=m
   else:s.view_layers[0].material_override=None
   shoot([n],n+mode,t,w,res=332)
 sys.exit()
# Source UVs. Projection per component keeps each object independently editable.
for o in list(s.objects):
 if o.type!='MESH':continue
 b.ops.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
 b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT')
 b.ops.uv.smart_project(island_margin=.012);b.ops.object.mode_set(mode='OBJECT')
 if 'Screen' in o.name:
  uv=o.data.uv_layers.new(name='Display')
  for loop in o.data.loops:
   v=o.data.vertices[loop.vertex_index].co
   uv.data[loop.index].uv=(v.x/o.dimensions.x+.5,v.z/o.dimensions.z+.5)
b.ops.object.select_all(action='DESELECT')
s.render.resolution_x=2400;s.render.resolution_y=620
c.location=(0,-40,6);aim(c,(0,0,3));c.data.ortho_scale=39
for l,x in lights:l.location.x=x*3;l.data.size=10;l.data.energy*=3
s.render.filepath='//../renders/overview.png'
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL';a.spaces.active.overlay.show_overlays=False
s.render.image_settings.file_format='PNG'
s.cycles.samples=8

b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(D/'Plaza.blend'),compress=True)
for l,x in lights:l.data.size=4;l.data.energy/=3
if 'save' in sys.argv:sys.exit()
prefs=b.context.preferences.addons['cycles'].preferences
if any(g.type=='OPTIX' for g in prefs.get_devices_for_type('OPTIX')):
 prefs.compute_device_type='OPTIX'
 for g in prefs.devices:g.use=g.type=='OPTIX'
 s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
s.cycles.samples=16
s.cycles.max_bounces=4
s.cycles.tile_size=768
for n in groups:
 t,w=frame(n)
 shoot([n],n+'Front',t,w,res=2048)
 shoot([n],n+'Angle',t,w*1.10,.63,.235,2048)
shoot(['Trails','Leaderboard'],'West',2.9,14.5,res=2560,ratio=2.05)
shoot(['Hybrids','Fusion','Sell'],'East',3.15,22.3,res=3328,ratio=2.8)
