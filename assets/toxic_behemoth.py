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
  if h=='F6F8FF':p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=1.15
  if h in fire:
   p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=.24
  mats[h]=m
 return mats[h]
fire=['9CDF04','B6FA02','EEFF68']
dark='21182D';hide='432250';plate='763697';rim='984DBC';ink='140E20';lime='9ACD09';gold='F7C10A';steel='4C4654';edge='98889F';acid=fire[0]
def empty(name,loc,parent=None):
 o=b.data.objects.new(name,None);sc.collection.objects.link(o);o.parent=parent;o.location=loc;o.empty_display_size=.16
 return o
root=empty('Toxic Behemoth',(0,0,0));root['species']=35
def joint(n,p):
 global j
 j=empty(n,p,root)
def obj(n,vs,fs,h,bev=0):
 me=b.data.meshes.new(n);me.from_pydata([V(v)-j.location for v in vs],[],fs);me.update()
 o=b.data.objects.new(n,me);sc.collection.objects.link(o);o.parent=j;me.materials.append(mat(h))
 if bev:
  mod=o.modifiers.new('Edge light','BEVEL');mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.58
 return o
def tube(n,path,h,N=12,bev=.025,axis=(1,0,0)):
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
def orb(n,p,r,h,sub=3):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=sub);o=b.context.object;o.name=n;o.parent=j;o.location=V(p)-j.location;o.scale=r;o.data.materials.append(mat(h));return o

def block(n,p,r,h,bevel=.1,rot=(0,0,0)):
 b.ops.mesh.primitive_cube_add()
 o=b.context.object;o.name=n;o.parent=j;o.location=V(p)-j.location;o.rotation_euler=rot
 for v in o.data.vertices:v.co=V([v.co[i]*r[i] for i in range(3)])
 o.data.materials.append(mat(h))
 m=o.modifiers.new('Rounded edges','BEVEL');m.width=bevel;m.segments=5
 o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def rod(n,p,q,r,h,tip=None):
 return tube(n,[(*p,r),(*q,tip if tip!=None else r)],h,48,min(.027,r*.14),(0,1,0) if abs(q[0]-p[0])>abs(q[2]-p[2]) else (1,0,0))
def tooth(p,q,r,h):
 a=V(p);d=V(q)-a
 tube('Fang',[(*a,r),(*(a+.52*d+V((0,-.04,0))),.65*r),(*q,.004)],h,16,0)
joint('Body',(0,0,2.36))
orb('Core',(0,0,2.4),(1.52,2.86,1.31),dark,4)
for i,y in enumerate([-1.74,-.52,.7,1.83]):
 orb('Carapace',(0,y,2.54),(1.6-.08*abs(i-1),1.07,1.23-.08*i),hide,4)
 for s in [-1,1]:
  orb('Shoulder',(s*1.15,y,2.54),(.76,.76,.77),plate)
  # Overlapping arched armor with a raised lip.
  for offset,h in [(0,'527407'),(.13,lime)]:
   vs=[];fs=[]
   for k in range(17):
    t=-1.235+2.47*k/16
    for r,x in [(1,.85),(1,1.949),(.74,1.949),(.74,.85)]:
     vs.append((s*(x+.21*cos(t)),y+.735*r*sin(t),2.31+offset+.888*r*cos(t)+(.4 if i==0 else .071-.045*i)))
    if k:
     for l in range(4):
      a=k*4+l;c=k*4+(l+1)%4;fs.append((a-4,c-4,c,a))
   fs.extend([(3,2,1,0),(64,65,66,67)])
   obj('Mantle',vs,fs,h,.055)
  for t in [-.78,.16] if i==0 else []:
   block('Ceramic stud',(s*1.8,y+.742*sin(t),2.44+.9*cos(t)+(.4 if i==0 else .071-.045*i)),(.196,.183,.106),'E4FA72',.055,(-t,.29*s,0))
for s,side in [(-1,'Left'),(1,'Right')]:
 for i,y in enumerate([-1.88,-.56,.73,1.94]):
  dy=[-1.236,-.29,.284,.91][i]
  x=[2.72,2.62,2.53,2.42][i]
  hip=V((s*1.42,y,2.52));knee=V((s*(x-.223),y+dy*.32,1.686));ankle=V((s*x,y+dy,.42))
  joint(['','MidFront','MidRear','Rear'][i]+side,hip)
  tube('Thigh',[(*hip,.399),(*hip.lerp(knee,.49),.473),(*hip.lerp(knee,.83),.364),(*knee,.338)],plate,24,.08,(0,1,0))
  orb('Knee',knee,(.386,.387,.363),hide)
  tube('Shank',[(*knee,.44),(*knee.lerp(ankle,.71),.367),(*(ankle-V((0,0,.115))),.42)],hide,24,.05)
  c=knee.lerp(ankle,.21)
  tube('Pauldron',[(s*1.33,y,2.552,.454),(s*1.59,y+dy*.15,2.467,.529),(s*1.809,y+dy*.32,2.261,.446)],plate,32,.12,(0,1,0))
  tube('Greave',[(*knee,.409),(*c,.475),(*knee.lerp(ankle,.55),.509)],lime,24,.06)
  for d in [(.876*s,-.48,0),(-.364*s,-.931,0)]:
   block('Rivet',c+V(d)*.478,(.116,.154,.128),'DBF572',.043,(-.23*dy,s*.143,-s*(.5 if d[0]*s>0 else 1.94)))
  f=ankle+V((0,-.085,-.42))
  tube('Foot',[(*(f+V((0,0,z))),w,l) for z,w,l in [(.005,.465,.5),(.19,.475,.52),(.37,.435,.44),(.51,.36,.345)]],dark,32,.056)
  for k in [-1,0,1]:
   p=f+V((k*.254,-.355+.048*abs(k),0))
   tube('Split hoof',[(*(p+V((k*z*.08,-.19+z*.45,z))),w,w*1.46) for z,w in [(.002,.136),(.13,.14),(.29,.115),(.355,.085)]],steel,24,.033)
joint('Head',(0,-2.05,2.61));head=j
orb('Neck',(0,-2.31,2.74),(1.18,.99,.995),hide,4)
tube('Braincase',[(0,-2.02,2.77,.98,.799),(0,-2.66,2.822,1.146,.829),(0,-3.25,2.78,.93,.529),(0,-3.85,2.64,.55,.209)],hide,32,.12)
tube('Crown',[(0,-1.97,3.09,.93,.53),(0,-2.69,3.23,1.035,.473),(0,-3.31,3.132,.776,.31),(0,-3.82,2.916,.474,.207),(0,-4.036,2.708,.282,.092)],plate,40,.097)
for s in [-1,1]:
 tube('Cheek plate',[(s*.82,-2.72,2.58,.31,.54),(s*.948,-3.06,2.446,.323,.432),(s*.82,-3.48,2.434,.232,.324),(s*.651,-3.822,2.467,.129,.153)],'693885',32,.118)
 tube('Temple',[(s*.71,-2.04,2.983,.46,.542),(s*.884,-2.66,3.047,.389,.516),(s*.885,-3.15,3.015,.272,.33),(s*.719,-3.66,2.912,.168,.124)],plate,32,.09)
 def slant(n,p,r,h):
  o=orb(n,(s*p[0],p[1],p[2]),r,h,4);o.rotation_euler=(.43,0,-s*.76)
 slant('Socket',(.691,-3.583,2.688),(.175,.464,.202),ink)
 slant('Venom iris',(.784,-3.73,2.674),(.072,.152,.108),'D5FF02')
 slant('Slit',(.806,-3.788,2.69),(.038,.043,.078),ink)
 orb('Glint',(s*.838,-3.796,2.738),(.022,)*3,'FFFFFF')
 tube('Brow',[(s*.117,-4.017,2.687,.107,.119),(s*.527,-3.828,2.784,.147,.193),(s*.93,-3.49,3.025,.129,.219),(s*1.098,-3.07,3.131,.072,.144)],'622B84',32,.04,(0,0,1))
 tube('Cheek flash',[(s*1.21,-3.172,2.458,.094),(s*1.15,-3.347,2.562,.12),(s*1.03,-3.55,2.566,.094),(s*.736,-3.861,2.39,.063)],lime,32,.035,(0,0,1))
 rod('Hub',(s*1.181,-3.201,2.45),(s*1.26,-3.201,2.45),.112,'CCDC45')
tube('Upper muzzle',[(0,-3.46,2.348,.797,.191),(0,-3.916,2.414,.712,.223),(0,-4.209,2.369,.653,.238),(0,-4.532,2.27,.521,.203),(0,-4.596,2.22,.465,.153)],lime,40,.069)
for s in [-1,1]:
 o=orb('Nostril',(s*.28,-4.486,2.437),(.083,.15,.063),'2D3C07')
 o.rotation_euler=(.54,-s*.38,-s*.324)
 for i,(x,y,z,r,l) in enumerate([(.421,-4.444,2.197,.107,.31),(.574,-4.179,2.232,.123,.357),(.651,-3.903,2.254,.119,.282),(.677,-3.624,2.287,.087,.198)]):
  tooth((s*x,y,z),(s*(x+.018),y+.044,z-l),r,'EEFF9D')
orb('Palate',(0,-3.869,2.204),(.625,.639,.111),'291020')
joint('Jaw',(0,-3.13,2.34));jaw=j
tube('Mandible',[(0,-3.001,2.237,.692,.222),(0,-3.472,2.027,.666,.171),(0,-3.982,1.934,.499,.143),(0,-4.283,1.968,.438,.143),(0,-4.396,2.037,.387,.098)],'8CC706',40,.051)
orb('Throat',(0,-3.36,2.206),(.531,.326,.233),'1A0B25')
orb('Tongue',(0,-3.938,2.081),(.36,.391,.122),'A4F218')
for s in [-1,1]:
 for i in range(3):
  tooth((s*(.347+.079*i),-4.191+.252*i,2.002),(s*(.383+.076*i),-4.247+.252*i,2.257-.031*i),.093,'EFFF68')
drops=[]
for x,z in [(.249,.469),(-.198,.212)]:
 start=V((x,-4.198,1.95))
 j=empty('Drip',start,jaw)
 drops.append(j)
 tube('Venom',[(x,-4.213,1.964,.094),(x,-4.199,1.826,.064),(x,-4.2,1.853-z,.04)],acid,24,.015)
 orb('Drop',(x,-4.2,1.853-z),(.081,.076,.126),acid)
 j.location-=jaw.location
jaw.parent=head;jaw.location-=head.location
head.rotation_euler.x=.061
head.location.y-=.18
head.location.z+=.385
for f,a in [(1,0),(16,0),(28,46),(34,42),(64,42),(78,0)]:
 for drip in drops:
  drip.rotation_euler.x=-math.radians(a)-head.rotation_euler.x;drip.keyframe_insert('rotation_euler',index=0,frame=f)
 jaw.rotation_euler.x=math.radians(a);jaw.keyframe_insert('rotation_euler',index=0,frame=f)
jaw.animation_data.action.name='Chase | Open jaw'
sc.frame_end=78;sc.render.fps=30;sc.frame_set(1)

joint('Back',(0,.45,3.25))
block('Underframe',(0,.45,3.48),(1.42,1.69,.29),dark,.165)
for i,y in enumerate([-.26,1.27]):
 a=V((0,y,3.7));d=V((0,[-.19,.24][i],1))
 for n,z,t,r,h in [('Seat',-.14,.22,.814,steel),('Clamp',.22,.33,.747,dark),('Reactor',.33,1.46,.66,fire[1]),('Seal',1.445,1.57,.71,ink),('Cap',1.57,1.825,.784,steel),('Trim',1.825,1.872,.721,edge),('Plug',1.87,2.013,.473,steel)]:
  rod(n,a+d*z,a+d*t,r,h)
 for k in range(16):
  angle=k*2.4;loc=a+d*(.47+.84*((k*7)%16)/16)+V((.64*cos(angle),.64*sin(angle),0))
  orb('Effervescence',loc,(.025+.012*(k%4),)*3,fire[2],2)
 for k in range(6):
  v=V((.649*cos(k*pi/3),.649*sin(k*pi/3),0))
  rod('Glass highlight',a+v+d*.35,a+v+d*1.43,.026,fire[2])
for s in [-1,1]:
 block('Reservoir',(s*1.337,.53,3.94),(.417,1.043,.775),plate,.16)
 block('Enamel',(s*1.754,.53,3.94),(.04,.91,.646),hide,.036)
 def badge(x,y,z):return (s*(x+.135),.53+y,3.94+z)
 rod('Hazard',badge(1.65,0,0),badge(1.7,0,0),.542,gold)
 rod('Atom',badge(1.69,0,0),badge(1.74,0,0),.096,ink)
 for k in range(3):
  vs=[];fs=[]
  for l in range(13):
   t=2*pi*k/3-pi/6+l*pi/36
   for r,x in [(.15,1.69),(.47,1.69),(.47,1.736),(.15,1.736)]:
    vs.append(badge(x,r*sin(t),-r*cos(t)))
   if l:
    for i in range(4):
     u=4*l+i;v=4*l+(i+1)%4;fs.append((u-4,v-4,v,u))
  fs.extend([(3,2,1,0),(48,49,50,51)])
  obj('Radiation',vs,fs,ink,.009)
 for sign in [-1,1]:
  a=V((s*.947,.54+sign*1.02,4.13))
  rod('Pump',a,a+V((0,sign*.49,0)),.335,steel)
  rod('Socket',a+V((0,sign*.46,0)),a+V((0,sign*.641,0)),.202,dark)
  path=[]
  for k in range(25):
   t=pi/2*k/24
   path.append((s*(.947+.21*sin(t)),a.y+sign*(.62+.913*sin(t)-.49*(1-cos(t))**3),3.05+1.08*cos(t)+.46*sin(2*t),.124))
  tube('Feed line',path,acid,24,0)
  for k in range(2,24,4):rod('Braid',V(path[k][:3]),V(path[k+1][:3]),.131,'60850B')
  rod('Inlet',V(path[-1][:3]),V(path[-3][:3]),.196,steel)
  rod('Feed anchor',V(path[-1][:3]),V((s*.72,a.y+sign*.59,2.91)),.158,dark)
for o in root.children_recursive:
 if o.type!='MESH':continue
 for f in o.data.polygons:f.use_smooth=True
 if o.name.split('.')[0] in ['Skull','Cheek','Core','Knee','Temple','Carapace','Shoulder','Neck']:
  o.modifiers.new('Silhouette','SUBSURF').levels=1
 if o.name.startswith(('Mantle','Radiation')):
  import bmesh
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
for h,m in mats.items():
 tree=m.node_tree;p=tree.nodes['Principled BSDF'];metal=h in (steel,edge,dark,lime,gold)
 p.inputs['Metallic'].default_value=.28 if h==lime else .62 if metal else .09
 p.inputs['Roughness'].default_value=.39 if metal else .52
 if h in fire:
  p.inputs['Emission Strength'].default_value=.28
  p.inputs['Coat Weight'].default_value=.68
 if h not in (steel,edge,dark,hide,plate,rim,lime):continue
 def node(n,x,y):
  v=tree.nodes.new('ShaderNode'+n);v.location=(x,y);return v
 link=tree.links.new
 co=node('TexCoord',-980,40)
 noise=node('TexNoise',-740,-210);noise.inputs['Scale'].default_value=38 if metal else 12
 link(co.outputs['Object'],noise.inputs[0])
 tex=node('TexVoronoi',-740,210);tex.feature='DISTANCE_TO_EDGE';tex.inputs['Scale'].default_value=8
 link(co.outputs['Object'],tex.inputs[0])
 ramp=node('ValToRGB',-482,190);link(noise.outputs[0] if metal else tex.outputs[0],ramp.inputs[0])
 for el,k,fac in zip(ramp.color_ramp.elements,[.32,.61] if metal else [.012,.089],[.87,1.08] if metal else [.655,1.08]):
  el.position=k;el.color=tuple(c*fac for c in m.diffuse_color[:3])+(1,)
 link(ramp.outputs[0],p.inputs['Base Color'])
 bump=node('Bump',-226,-130);bump.inputs['Strength'].default_value=.32;bump.inputs['Distance'].default_value=.009 if metal else .009
 link(noise.outputs[0] if metal else ramp.outputs[0],bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
sc.world=b.data.worlds.new('Studio');sc.world.color=(.47,.48,.62)
b.ops.mesh.primitive_plane_add(size=2500,location=(0,0,-.022));floor=b.context.object;floor.name='Backdrop';floor.data.materials.append(mat('F6F8FF'))
def aim(o,p):o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size,color in [((-5,-6,10),1050,5,(1,.88,.8)),((4,-4,7),750,4,(.92,.89,1)),((1,4,8),1450,4,(1,.73,.62))]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,2))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
def view(pos,target,w):
 cam.location=pos;aim(cam,target);cam.data.ortho_scale=w
view((18,-14,4.19),(0,-.601,2.91),10.24)
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.render.resolution_x=840;sc.render.resolution_y=600;sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.88
def render(n,f):
 sc.frame_set(f);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

for o in sc.objects:
 if o.parent:continue
 o.location*=6
 if o.type=='LIGHT':
  o.data.energy*=36;o.data.size*=6
 elif o==cam:cam.data.ortho_scale*=6;cam.data.clip_end=20000
 else:o.scale*=6
for m in mats.values():
 for n in m.node_tree.nodes:
  if n.type=='BUMP':n.inputs['Distance'].default_value*=6
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
  space.overlay.show_overlays=False;space.shading.type='MATERIAL'
b.ops.object.select_all(action='DESELECT')
sc.render.resolution_x=1190;sc.render.resolution_y=850;sc.cycles.samples=8
sc.render.filepath='//ToxicBehemoth.png'
sc.timeline_markers.new('Idle',frame=1)
sc.timeline_markers.new('Chase',frame=16)
sc.timeline_markers.new('Settle',frame=64)
path=str(out/'ToxicBehemoth.blend')
b.ops.wm.save_as_mainfile(filepath=path,compress=True)
b.ops.wm.open_mainfile(filepath=path)
sc=b.context.scene
root=b.data.objects['Toxic Behemoth']
jaw=b.data.objects['Jaw']
assert jaw.parent.name=='Head' and root['species']==35
for f,a in [(1,0),(34,42),(64,42),(78,0)]:
 sc.frame_set(f)
 assert abs(math.degrees(jaw.rotation_euler.x)-a)<.001
sc.frame_set(1)
dg=b.context.evaluated_depsgraph_get()
meshes=[o.evaluated_get(dg) for o in root.children_recursive if o.type=='MESH']
assert all(o.data.materials for o in meshes)
feet=[min((o.matrix_world@v.co).z for v in o.data.vertices) for o in meshes if o.name.startswith('Foot')]
assert len(feet)==8 and max(feet)-min(feet)<.001
pts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
print('Bounds', [round(max(a)-min(a),2) for a in zip(*pts)],'tris',sum(len(o.data.loop_triangles) for o in meshes),flush=True)
render('ToxicRest',1)
render('ToxicChase',34)
