import bpy as b, math
if not b.app.background:
 raise RuntimeError("Run in a separate background process")
from pathlib import Path
from mathutils import Vector as V
from math import sin,cos,pi
out=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
mats={}
def mat(h):
 if h not in mats:
  m=b.data.materials.new(h);m.use_nodes=True
  c=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
  m.diffuse_color=c;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=c;p.inputs['Roughness'].default_value=.43
  if h=='F6F8FF':p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value= .14
  if h=='C4FB08':
   p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=.24
  mats[h]=m
 return mats[h]
def empty(name,loc,parent=None):
 o=b.data.objects.new(name,None);sc.collection.objects.link(o);o.parent=parent;o.location=loc;o.empty_display_size=.16
 return o
root=empty('Glacier Wolf',(0,0,0));root['species']=14
def joint(n,p):
 global j
 j=empty(n,p,root)
def obj(n,vs,fs,h,bev=0):
 me=b.data.meshes.new(n);me.from_pydata([V(v)-j.location for v in vs],[],fs);me.update()
 o=b.data.objects.new(n,me);sc.collection.objects.link(o);o.parent=j;me.materials.append(mat(h))
 if bev:
  mod=o.modifiers.new('Edge light','BEVEL');mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.58
 return o
def tube(n,path,h,N=12,bev=.025,axis=(0,1,0)):
 N=max(N,24);vs=[];fs=[];ps=[V(k[:3]) for k in path];a=V(axis)
 for i,k in enumerate(path):
  t=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized()
  u=t.cross(a).normalized();a=u.cross(t).normalized()
  for l in range(N):
   w=2*pi*(l+.5)/N
   vs.append(ps[i]+a*(k[3]*cos(w))+u*(k[-1]*sin(w)))
   if i:
    q=i*N+l;r=i*N+(l+1)%N;fs.append((q-N,r-N,r,q))
 fs.extend([list(reversed(range(N))),list(range(len(vs)-N,len(vs)))])
 return obj(n,vs,fs,h,bev)
def orb(n,p,r,h,sub=4):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=sub);o=b.context.object;o.name=n;o.parent=j;o.location=V(p)-j.location;o.scale=r;o.data.materials.append(mat(h));return o

W='EEF5FF';B='829ECB';D='455E8D';I='1EACF4';A='65DBFF';K='11182F';C='B7CEF1'
def s(n,h,*p):
 o=tube(n,p,h,24,0);o.modifiers.new('Silk','SUBSURF').levels=2;return o
def tuft(a,b1,w,h,yw=.7):
 a=V(a);v=V(b1)-a
 return s('Ice mantle',h,*[(*(a+v*t+V((0,0,w*z))),w*r*yw,w*r) for t,r,z in [(0,.25,0),(.28,1,.1),(.58,.85,.15),(.92,.19,0),(1,.02,0)]])
joint('Body',(0,0,3))
s('Ribcage',B,(-2.9,0,2.85,.32,.42),(-2.35,0,2.92,.89,.99),(-1.32,0,3,.69,.74),(.45,0,3,1,1.2),(1.33,0,3.27,.85,.98),(1.65,0,3.6,.46,.5))
s('Ruff',C,(.48,0,2.7,.74,.71),(1,0,3.5,1.05,1.14),(1.76,0,4.28,.82,.88),(2,0,4.45,.6,.62))
joint('Tail',(-2.46,0,3.23))
s('Plume',D,(-2.36,0,3.18,.36),(-3.36,0,3.4,.44),(-4.32,0,2.52,.7),(-5.3,0,1.99,.38),(-6,0,1.8,.015))
for i in range(4):
 x=-2.6-i*.62;z=3.71-i*.36
 tuft((x,-.25,z),(x-1.85,-.45,z-.14-i*.23),.44,[I,A,I,'429BD7'][i],1.2)
for k in [-1,1]:
 y=k*.69;far=k==1
 for fore in [True,False]:
  x=.75 if fore else -2.1
  joint(('Fore' if fore else 'Hind')+str(k),(x,y,3))
  if fore:
   e=(.57 if not far else .92,y,2.22);w=(1.55 if not far else 2,y,.99 if not far else .51)
   s('Shoulder',B,(x,y,3.65,.28),(x,y,3.14,.56),(*e,.4),(.54,y,2.06,.22))
   s('Radius',C if not far else B,(e[0],y,2.47,.32),(*e,.42),((e[0]+w[0])/2,y,1.64,.34),(*w,.25))
  else:
   e=(-2.73 if not far else -1.65,y,1.85);w=(-3.36 if not far else -1.59,y,.51)
   s('Haunch',C if not far else D,(-2.12,y,3.62,.27),(-2.05,y,2.98,.68),(-2.22,y,2.35,.72),(*e,.43), (e[0]-.12,y,1.83,.21))
   s('Hock',B,(e[0]+.12,y,2.23,.31),(*e,.43),((w[0]+e[0])/2,y,1.18,.34),(*w,.27))
   if not far:
    o=orb('Glacial rune',(-2.12,-1.36,2.73),(.17,.064,.24),I);o.rotation_euler.y=.32
    orb('Rune core',(-2.12,-1.42,2.73),(.064,.023,.115),A)
  x,y,z=w
  s('Pastern',B,(x,y,z+.23,.25),(x,y,z,.3),(x+.14,y,z-.26,.29))
  for i in [-1,0,1]:
   t=y+i*.242
   s('Paw',B if far else '8FB5DF',(x+.19,t,z-.524,.17,.29),(x+.24,t,z-.45,.18,.33),(x+.11,t,z-.07,.16,.3),(x,t,z+.15,.11,.17))
joint('Head',(1.54,0,4.11))
orb('Skull',(2.15,0,4.19),(1.17,.96,1),W,5)
for k in [-1,1]:
 for x,z,u,v,w,h,y in [(1.86,4.62,.12,5.28,.44,I,.42),(1.7,4.3,-.34,4.44,.49,'388FE3',.57),(1.41,4.04,-.22,3.24,.46,I,.67),(2.35,4.19,.77,4.52,.4,W,.82),(2.46,4.05,1.11,3.21,.39,W,.84),(2.43,4.04,1.75,2.52,.41,W,.45),(2.57,4,2.27,2.98,.29,C,.24)]:
  tuft((x,k*y,z),(u,k*y*1.18,v),w,h)
 tuft((2,k*.52,4.74),(1.13,k*.96,5.94),.49,W)
 tuft((1.89,k*.77,4.8),(1.24,k*1.02,5.76),.29,D,.55)
 tuft((2.51,k*.32,4.94),(1.85,k*.37,5.99),.32,I)
 def eye(n,p,r,h):
  o=orb(n,(p[0],k*p[1],p[2]),r,h);o.rotation_euler.z=-k*.61;o.rotation_euler.y=.32
 eye('Eyelid',(2.75,.717,4.49),(.514,.126,.36),K)
 eye('Iris',(2.811,.809,4.46),(.31,.069,.268),'00C9FF')
 eye('Pupil',(2.9,.82,4.52),(.167,.06,.21),K)
 eye('Reflection',(2.88,.891,4.581),(.066,.035,.074),'F6F8FF')
 s('Brow',C,(2.08,k*.89,5.1,.06),(2.58,k*.93,4.81,.23),(3.13,k*.62,4.47,.16),(3.21,k*.41,4.53,.065))
s('Muzzle',W,(2.51,0,4.12,.76,.55),(2.95,0,4.06,.674,.414),(3.76,0,3.92,.47,.31),(3.99,0,3.96,.32,.19))
s('Nose',K,(3.83,0,3.8,.1,.082),(3.95,0,4.04,.419,.199),(3.93,0,4.22,.34,.15))
s('Palate','351B2D',(2.8,0,3.76,.57,.12),(3.35,0,3.654,.53,.11),(3.87,0,3.67,.32,.06))
for k in [-1,1]:
 s('Fang','FFF8E7',(3.53,k*.397,3.74,.086),(3.52,k*.4,3.63,.065),(3.49,k*.39,3.5,.005))
joint('Jaw',(2.63,0,3.82))
s('Mandible',W,(2.43,0,3.72,.68,.31),(2.87,0,3.55,.569,.21),(3.58,0,3.43,.43,.18),(3.84,0,3.56,.3,.108))
s('Gums','561D32',(2.57,0,3.84,.56,.197),(3.16,0,3.57,.495,.124),(3.8,0,3.56,.33,.048))
orb('Tongue',(3.18,0,3.62),(.43,.314,.093),'DD5567')
for f,d in [(1,0),(12,0),(20,23),(31,19),(40,0)]:
 j.rotation_euler.y=math.radians(d if d else -6);j.keyframe_insert('rotation_euler',frame=f)
sc.frame_end=40
for o in sc.objects:
 if o.type=='MESH':
  for p in o.data.polygons:p.use_smooth=True
for h,m in list(mats.items()):
 if h in [K,'F6F8FF','00C9FF']:continue
 nodes=m.node_tree.nodes;link=m.node_tree.links.new;p=nodes['Principled BSDF']
 p.inputs['Roughness'].default_value=.64;p.inputs['Sheen Weight'].default_value=.21
 noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=64
 mapping=nodes.new('ShaderNodeVectorMath');mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(.29,1,1.6)
 link(nodes.new('ShaderNodeTexCoord').outputs['Generated'],mapping.inputs[0]);link(mapping.outputs[0],noise.inputs[0])
 bump=nodes.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.026;bump.inputs['Strength'].default_value=.34
 link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
orbground=mat('F6F8FF')
b.ops.mesh.primitive_plane_add(size=600);b.context.object.data.materials.append(orbground)
sc.world=b.data.worlds.new('Studio');sc.world.color=(.79,.84,.99)

def aim(o,p):o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size,color in [((-5,-6,10),1050,5,(1,.88,.8)),((4,-4,7),750,4,(.92,.89,1)),((1,4,8),960,5,(.76,.88,1)),((-6,3,5),470,3,(.38,.86,1))]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,2))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
def view(pos,target,w):
 cam.location=pos;aim(cam,target);cam.data.ortho_scale=w
view((16,-32,6),(-.88,0,2.96),11.3)
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.cycles.use_denoising=True;sc.render.resolution_x=1120;sc.render.resolution_y=800;sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.92
def render(n,f):
 sc.frame_set(f);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

for o in sc.objects:
 if o.parent:continue
 o.location*=3
 if o.type=='LIGHT':
  o.data.energy*=9;o.data.size*=3
 elif o==cam:cam.data.ortho_scale*=3;cam.data.clip_end=20000
 else:o.scale*=3
for m in mats.values():
 for n in m.node_tree.nodes:
  if n.type=='BUMP':n.inputs['Distance'].default_value*=3
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
  space.overlay.show_overlays=False;space.shading.type='MATERIAL'
sc.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'GlacierWolf.blend'))
render('Wolf',1)
render('WolfChase',20)

