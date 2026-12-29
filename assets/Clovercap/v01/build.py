import bpy as b,bmesh,sys,os
from math import *
from mathutils import Vector as V
from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parent
os.chdir(D)
mode=sys.argv[-1]
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.render.engine='CYCLES';S.cycles.samples=4;S.cycles.max_bounces=3;S.cycles.use_denoising=True
S.render.use_persistent_data=True;S.render.film_transparent=True;S.render.resolution_percentage=100
S.view_settings.view_transform='Standard'
S.world=b.data.worlds.new('Skylight');S.world.color=(.23,.24,.3)
def col(n):
 c=b.data.collections.new(n);S.collection.children.link(c);return c
def obj(n,d=None):
 o=b.data.objects.new(n,d);C.objects.link(o);return o
def rgb(h):return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)]+[1]
def mat(n,h,r=.46,end=None,uv=False):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=rgb(h)
 a=m.node_tree;p=a.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=r;p.inputs['Base Color'].default_value=rgb(h)
 if end:
  t=a.nodes.new('ShaderNodeTexCoord');t.location=(-850,0)
  s=a.nodes.new('ShaderNodeSeparateXYZ');s.location=(-650,0)
  g=a.nodes.new('ShaderNodeValToRGB');g.location=(-450,0)
  for e,k in zip(g.color_ramp.elements,[h,end]):e.color=rgb(k)
  for u,v in [(t.outputs['UV' if uv else 'Generated'],s.inputs[0]),(s.outputs[1 if uv else 2],g.inputs[0]),(g.outputs[0],p.inputs['Base Color'])]:a.links.new(u,v)
 return m
skin=mat('Orchard','577701',.46,'b9e00b');fold=mat('Olive','516809',.49,'96bc12');lip=mat('Lemon','99bf0b',.42,'e1fc42')
cream=mat('Vanilla','d6ab73',.49,'fff0cc');toe=mat('Butter','dabe64',.44,'fff7b6')
black=mat('Licorice','130c13',.15);iris=mat('Plum','ac707a',.19,'211425');glint=mat('Catchlight','ffffff',.17)
wine=mat('Palate','620701',.6,'190101');tongue=mat('Coral','ff8271',.42,'dd3426')
leaf=mat('Lamina','89af0a',.51,'b1d321',True);under=mat('Reverse','425c03',.54,'85a70b',True);edge=mat('Rind','a6cd17',.42,'d6ef48',True)
stem=mat('Stalk','49620a',.51,'648606');tile=mat('Bud','bad72c',.4,'ebff84')
def mesh(n,v,f,m,sub=1):
 d=b.data.meshes.new(n);d.from_pydata(v,[],f);d.materials.append(m);o=obj(n,d)
 bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(d);bm.free()
 for p in d.polygons:p.use_smooth=True
 if sub:
  a=o.modifiers.new('Surface','SUBSURF');a.levels=a.render_levels=sub
 return o
def loft(n,rings,m,sub=1):
 k=len(rings[0]);l=len(rings)
 f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(l-1) for j in range(k)]
 return mesh(n,sum(rings,[]),f+[tuple(range(k)),tuple(range((l-1)*k,l*k))],m,sub)
def ring(n,rows,m,k=24,q=1,sub=1):
 def a(x):return copysign(abs(x)**q,x)
 return loft(n,[[(x+w*a(sin(t)),y-h*a(cos(t)),z) for t in [2*pi*i/k for i in range(k)]] for x,y,z,w,h in rows],m,sub)
def oval(n,pos,size,m,rot=(0,0,0),q=1):
 x,y,z=size
 o=ring(n,[(0,0,z*copysign(abs(sin(i*pi/16))**q,i),x*cos(i*pi/16)**q,y*cos(i*pi/16)**q) for i in range(-7,8)],m,20,q)
 o.location=pos;o.rotation_euler=rot;return o
for m in [wine,black,iris,tongue]:
 m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.085 if m==wine else .18
C=col('01  •  Body')
ring('Spine and rump',[(0,24,6,24,33),(0,29,10,62,68),(0,35,38,97,94),(0,36,88,109,99),(0,28,130,100,95),(0,5,164,80,76),(0,-12,190,50,49),(0,-24,198,18,18)],skin,32)
# Arched front sections
def arch(x):return 161-35*(x/100)**2
def low(x):return arch(x)-48*max(0,1-(x/46)**2)**.74
def depth(x):return -119+58*(x/100)**2
ts=[i*pi/48 for i in range(96)]
rings=[]
for w,y,h,z,a in [(18,-47,16,16,0),(49,-46,49,23,0),(75,-45,64,53,0),(87,-46,70,91,0),(87,-46,72,101,.6),(87,-47,72,0,1),(86,-41,69,0,1),(76,-23,52,0,1)]:
 rings.append([(w*sin(t),y-h*cos(t),z*(1-a)+a*low(w*sin(t))) for t in ts])
loft('Throat • smile border',rings,cream,2)
loft('Upper lip and bridge',[[(w*sin(t),y-h*cos(t),z-a*sin(t)**2) for t in ts] for w,y,h,z,a in [(95,-55,63,160,34),(101,-56,67,159,35),(104,-56,68,165,36),(102,-54,68,173,35),(88,-46,65,183,28),(58,-42,47,196,13),(25,-39,26,198,3)]],lip,2)
C=col('02  •  Smile')
oval('Palate',(0,-90,143),(51,22,36),wine)
oval('Tongue',(0,-108,120),(25,7,16),tongue)
for s in (-1,1):oval('Naris',(s*14,-109,182.2),(3.8,2.6,2),black,(.63,0,-s*.25))
C=col('03  •  Eyes')
for s in (-1,1):
 x=s*65
 oval('Orbital mound',(s*62,-48,176),(46,54,51),skin,(-.25,s*.16,0))
 o=obj('Gaze');o.location=(x,-89,184);o.rotation_euler=(0,0,s*.24)
 for n,p,r,m in [('Lid',(0,0,0),(34,16,37),lip),('Socket',(0,-4,0),(31,15,33),black),('Iris',(0,-7,0),(28,15,30),iris),('Pupil',(-s*1,-11,4),(25,14,26),black),('Reflection',(-9,-23,15),(9.3,1.6,9),glint)]:
  a=oval(n,p,r,m);a.parent=o
C=col('04  •  Limbs')
for s in (-1,1):
 oval('Haunch',(s*101,38,54),(51,78,52),skin,(.18,-s*.18,s*.15),.88)
 oval('Fold',(s*96,42,24),(49,72,24),fold)
 oval('Hock',(s*117,-20,13),(33,44,13),skin,q=.75)
 for i in (-1,0,1):oval('Rear pad',(s*(119+21*i),-63+5*i*i,13.8-2*i*i),(14,22-3*i*i,14-2*i*i),toe,q=.78)
oval('Free shoulder',(-83,-53,65),(33,34,35),fold)
ring('Planted arm',[(-69,-106,3,21,22),(-73,-102,12,31,30),(-77,-91,38,34,36),(-89,-76,69,32,31),(-92,-63,85,16,17)],skin,24,.86,2)
for i in (-1,0,1):oval('Fore pad',(-69+i*22,-124+6*i*i,15.8-3*i*i),(15,21,16-3*i*i),toe,q=.78)
oval('Holding arm',(83,-55,61),(32,43,33),fold)
def stud(loc,normal,size):
 o=ring('Spring tile',[(0,0,z,size*f,size*f) for z,f in [(-6,.92),(-5,1),(2,1),(5,.93),(5,.73)]],tile,24,.2,2)
 o.location=loc;o.rotation_euler=V(normal).to_track_quat('Z','Y').to_euler()
for s in (-1,1):
 stud((s*128,-10,85),(s*.65,-.58,.62),15)
 stud((s*144,19,79),(s*.96,-.16,.47),11)
stud((-94,-119,48),(-.36,-.87,.45),13)
C=col('05  •  Grip')
oval('Palm',(98,-94,62),(23,23,29),skin)
for i in (-1,0,1):oval('Curl',(85+i*5,-119,64+i*15),(19,14,10),skin if i!=0 else lip,(0,.27,0),.78)
oval('Thumb',(76,-94,66),(13,13,21),skin,(0,.38,0))
C=col('06  •  Parasol')
hub=V((98,15,320));prop=obj('Handle pivot');prop.location=(88,-108,65)
d=b.data.curves.new('Living stem','CURVE');d.dimensions='3D';d.bevel_depth=10;d.bevel_resolution=4;d.use_fill_caps=True;d.materials.append(stem)
sp=d.splines.new('BEZIER');sp.bezier_points.add(6)
for p,v,r in zip(sp.bezier_points,[(56,-106,7),(72,-110,29),(89,-109,65),(126,-89,168),(130,-26,223),(104,12,274),hub],[.75,1,1,1,.97,1.07,1.15]):
 p.co=v;p.radius=r;p.handle_left_type=p.handle_right_type='AUTO'
obj('Stem',d)
oval('Stem heel',(56,-106,7),(7.6,7.6,7.25),stem)
shade=mat('Clover shade','587803',.49,'91ae12',True)
oval('Crown union',hub,(13,13,7),skin)
oval('Stalk union',(104,12,274),(13,13,7),stem)
def blade(i,ang,L,W,h):
 u=V((cos(ang),sin(ang),0));v=V((-u.y,u.x,0))
 rows=[];uv=[]
 for t in [.0,.09,.25,.48,.67,.80,.90,.96,.99,.998,.9999]:
  row=[]
  for j in range(48):
   a=j*pi/24;x=sin(a);y=cos(a)
   l=L*t
   w=W*x*(.006+sin(pi*t**1.38)**.48)
   w=copysign(min(abs(w),(.78 if i in (1,4) else .85)*l*abs(x)+1),w)
   l-=L*.069*exp(-12*(w/W)**2)*t**4
   P=u*l+v*w
   P.z=-.29*P.x+.57*P.y+9*sin(t*pi*.86)+([.04,-.09,-.08,.05,.12,0,-.12,0][i-1])*w+h*t**2+(13*copysign(abs(y)**.27,y)-7*exp(-120*x*x)-5*x*x)*(.043+sin(pi*t))**.16*min(1,.25+t*2.9)*min(1,((1-t)/.07)**.41)
   row.append(P+(hub if i<=4 else V((104,12,274))));uv.append(((x+1)/2,t))
  rows.append(row)
 o=loft(('Upper ' if i<=4 else 'Lower ')+'Leaf '+str((i-1)%4+1),rows,leaf if i<=4 else shade,2);me=o.data;me.materials.append(under);me.materials.append(edge)
 layer=me.uv_layers.new()
 for p in me.polygons:
  for j in p.loop_indices:layer.data[j].uv=uv[me.loops[j].vertex_index]
  if len(p.vertices)==4:
   y=cos((min(p.vertices)%48+.5)*pi/24)
   p.material_index=1 if y<0 else 2 if y<.115 else 0
for i,args in enumerate([(2.55,162,69,-53),(.86,151,66,-29),(-.68,168,67,-19),(-2.19,131,66,1),(3.18,210,74,-43),(1.6,124,58,-46),(.03,126,57,-31),(-1.48,73,38,2)]):blade(i+1,*args)
b.context.view_layer.update()
for o in list(C.objects):
 if o!=prop:o.parent=prop;o.matrix_parent_inverse=prop.matrix_world.inverted()
from mathutils.bvhtree import BVHTree
import itertools
dg=b.context.evaluated_depsgraph_get()
leaves=[o for o in S.objects if 'Leaf ' in o.name]
trees={o:BVHTree.FromObject(o,dg) for o in leaves}
for a,c in itertools.combinations(leaves,2):
 hits=trees[a].overlap(trees[c])
 if hits:
  me=a.evaluated_get(dg).data
  print(a.name,c.name,len(hits),round(max((me.polygons[x].center-(hub if 'Upper' in a.name else V((104,12,274)))).length for x,y in hits)))
if mode=='scan':sys.exit(0)
for i,tag in enumerate(['Upper','Lower']):
 group=obj(tag+' clover • four leaflets');group.parent=prop;group.location=(hub if i==0 else V((104,12,274)))-prop.location
 b.context.view_layer.update()
 for o in leaves+[b.data.objects[['Crown union','Stalk union'][i]]]:
  if o in leaves and not o.name.startswith(tag):continue
  matworld=o.matrix_world.copy();o.parent=group;o.matrix_parent_inverse=group.matrix_world.inverted();o.matrix_basis=matworld
C=col('07  •  Studio')
def aim(o,p,t):o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
for n,p,w,e in [('Key',(-360,-450,710),460,7200000),('Fill',(310,-500,260),420,4000000),('Rim',(0,360,650),410,5500000)]:
 d=b.data.lights.new(n,'AREA');d.energy=e*.39;d.shape='DISK';d.size=w;aim(obj(n,d),p,(0,0,135))
cams=[]
for n,a,h,x in [('Hero',-26,3,38),('Front',0,3,33),('Side',-71,3,0),('Quarter',-139,5,-27),('Rear',180,5,-30),('Top',0,49,37)]:
 d=b.data.cameras.new(n);d.clip_end=3500;d.type='ORTHO';d.ortho_scale=525 if n=='Top' else 482 if n in ['Rear','Quarter'] else 455
 o=obj(n,d);cams.append(o);a=radians(a);h=radians(h)
 t=V((x*cos(a),x*sin(a),190 if n!='Top' else 207))
 aim(o,t+V((sin(a)*cos(h),-cos(a)*cos(h),sin(h)))*900,t)
def render(i,name,size=360):
 S.camera=cams[i];S.render.resolution_x=S.render.resolution_y=size;S.render.filepath=str(D/(name+'.png'));b.ops.render.render(write_still=True)

if mode in ['floor','final','proof']:
 floor=mesh('Shadow',[(-2000,-2000,0),(2000,-2000,0),(2000,2000,0),(-2000,2000,0)],[(0,1,2,3)],mat('Sky','bccbea'),0)
 floor.is_shadow_catcher=True;S.cycles.samples=8
if mode in ['flat','clay']:
 m=mat('Check','777777' if mode=='clay' else '000000')
 if mode=='flat':m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
 S.view_layers[0].material_override=m
if mode=='agx':S.view_settings.view_transform='AgX'
if mode in ['final','proof']:
 C=col('08  •  Guides • toggle visibility')
 b.context.view_layer.update()
 for i,cam in enumerate(cams):
  im=b.data.images.load(str(D/f'qa/guide{i}.png'));im.pack()
  g=obj('Guide • '+cam.name);g.empty_display_type='IMAGE';g.data=im;g.empty_display_size=455;g.matrix_world=cam.matrix_world.copy();g.location+=cam.rotation_euler.to_matrix()@V((0,0,-1180));g.color[3]=.5;g.hide_render=True;g.hide_viewport=True
 C.hide_render=True
 S.unit_settings.system='METRIC';S.unit_settings.scale_length=.002
 S.camera=cams[0];S.cycles.samples=12;S.render.resolution_x=S.render.resolution_y=2048
 S.render.filepath='//Delivery/Hero.png'
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   v=a.spaces.active;v.clip_end=6000;v.region_3d.view_distance=670;v.region_3d.view_location=(38,0,190);v.region_3d.view_rotation=cams[0].rotation_euler.to_quaternion();v.region_3d.view_perspective='ORTHO';v.overlay.show_overlays=False;v.shading.color_type='MATERIAL'
 dg=b.context.evaluated_depsgraph_get()
 for o in S.objects:
  if o.type!='MESH' or o==floor:continue
  me=o.evaluated_get(dg).data;bm=bmesh.new();bm.from_mesh(me)
  assert all(e.is_manifold for e in bm.edges),o.name
  if 'pad' in o.name or 'heel' in o.name:
   bottom=min((o.matrix_world@v.co).z for v in me.vertices)
   o.location.z-=bottom
  bm.free()
 if mode=='final':
  b.context.preferences.filepaths.save_version=0
  b.ops.wm.save_as_mainfile(filepath=str(D/'Clovercap_Master.blend'))
  prefs=b.context.preferences.addons['cycles'].preferences
  prefs.compute_device_type='CUDA';prefs.refresh_devices()
  if any(x.type=='CUDA' for x in prefs.devices):
   for x in prefs.devices:x.use=x.type=='CUDA'
   S.cycles.device='GPU'
  render(0,'Delivery/Hero',2048)
  for i in range(1,6):render(i,'Delivery/'+cams[i].name,1024)
 else:
  S.cycles.samples=7
  render(0,'qa/Proof',750)
  for i in range(1,6):render(i,'qa/P'+str(i),300)
elif mode=='check':
 for i,t in enumerate([(-1,-122,156),(89,-110,66),(89,-110,66),(94,0,305),(0,-105,130)]):
  for o in b.data.collections['05  •  Grip'].objects:o.hide_render=i==2
  cam=cams[1];cam.data.ortho_scale=[240,114,114,200,215][i]
  aim(cam,V(t)+V((180 if i in [1,2] else -105,-700,-420 if i==4 else 60)),t);render(1,'qa/zoom'+str(i))
else:
 for i in ([0,1,2] if mode=='floor' else range(6)):render(i,'qa/'+mode+str(i),320)
