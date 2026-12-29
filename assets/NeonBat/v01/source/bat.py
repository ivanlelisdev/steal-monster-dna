import bpy as b,bmesh,numpy as np,sys,math,os
from math import pi,sin,cos,sqrt
from mathutils import Vector as V
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parents[1];Q=D/'qa';R=D/'renders';P=D/'source'
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.unit_settings.system='METRIC'
b.context.preferences.filepaths.save_version=0
K=.003
def pt(p):return (p[0]*K,-p[2]*K,(460-p[1])*K)
def coll(n):
 a=b.data.collections.new(n);s.collection.children.link(a);return a
G,H,W,E,A,L,C,Ref=[coll(i) for i in ['01 • Body','02 • Skull','03 • Flight surfaces','04 • Expression','05 • Ears','06 • Softboxes','07 • Orthographic','08 • Guides']]
def col(h):return tuple((v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in (0,2,4)])+(1,)
def mat(n,h,r=.48,glow=0,h2=None):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=col(h)
 nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=col(h);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.145
 if glow:p.inputs['Emission Color'].default_value=col(h);p.inputs['Emission Strength'].default_value=glow
 if h2:
  a=nt.nodes.new('ShaderNodeTexCoord');a.location=(-930,80);z=nt.nodes.new('ShaderNodeSeparateXYZ');z.location=(-730,80);v=nt.nodes.new('ShaderNodeValToRGB');v.location=(-510,80)
  v.color_ramp.elements[0].color=col(h);v.color_ramp.elements[1].color=col(h2)
  nt.links.new(a.outputs[0],z.inputs[0]);nt.links.new(z.outputs[2],v.inputs[0]);nt.links.new(v.outputs[0],p.inputs[0])
 return m
plum=mat('Damson','30183f',h2='674184');rib=mat('Flight spar','261036',h2='573076');dark=mat('Aubergine','1e0b2b');lav=mat('Crown facet','5c3574',h2='9b66b5')
rose=mat('Raspberry','f139d0',.47,.09,'8b106f');fold=mat('Ear fold','ff72ea',.42,.15,'dd1ebc');bib=mat('Bib','2a1237',h2='421952');belly=mat('Heart','b5218e',.48,.09,'ed49c2')
thumb=mat('Spur','44114f',.4,0,'ff4ce9');sig=mat('Pulse','f635ce',.35,.28,'ff82f6');pink=mat('Streak','ffd2fa',.42,.63)
def geom(n,vs,fs,m,c,be=0,smooth=True,mirror=False,uv=None):
 me=b.data.meshes.new(n);me.from_pydata([pt(p) for p in vs],[],fs);me.update();me.materials.append(m)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),n
 bm.to_mesh(me);bm.free()
 if uv:
  a=me.uv_layers.new(name='Sail')
  for l in me.loops:a.data[l.index].uv=uv[l.vertex_index]
 o=b.data.objects.new(n,me);c.objects.link(o)
 for f in me.polygons:f.use_smooth=smooth
 if mirror:o.modifiers.new('Bilateral','MIRROR')
 if be:
  q=o.modifiers.new('Soft edges','BEVEL');q.width=be*K;q.segments=3;q.angle_limit=.34;q.harden_normals=True
  o.modifiers.new('Facet normals','WEIGHTED_NORMAL')
 return o
def loft(n,rows,m,c=G,be=0,sm=True,mir=False):
 k=len(rows[0]);v=sum(rows,[]);f=[list(range(k)),list(range(len(v)-k,len(v)))]
 for j in range(0,len(v)-k,k):
  for i in range(k):
   a=j+i;t=j+(i+1)%k;f.append((a,t,t+k,a+k))
 return geom(n,v,f,m,c,be,sm,mir)
def circ(N):return [(cos(i*2*pi/N),sin(i*2*pi/N)) for i in range(N)]
def mass(n,seq,m,c=G,mir=False,N=24):
 return loft(n,[[(x+r*u,y,d+w*v) for u,v in circ(N)] for x,y,d,r,w in seq],m,c,0,True,mir)
def curve(seq,t):
 if len(seq)==1:return V(seq[0])
 return curve([V(a).lerp(V(z),t) for a,z in zip(seq,seq[1:])],t)
def spine(n,seq,r,m=rib,c=W,N=24,mir=True):
 rows=[]
 for i in range(N+1):
  t=i/N;a=curve(seq,t);tang=(curve(seq,t+.001)-curve(seq,t-.001)).normalized();v=tang.cross(V((0,0,1))).normalized();w=v.cross(tang).normalized()
  size=np.interp(t,np.linspace(0,1,len(r)),r)
  rows.append([a+(v*u+w*h*.94)*size for u,h in circ(10)])
 return loft(n,rows,m,c,.38,False,mir)
def leaf(n,outline,cen,levels,m,c,mir=True,be=.6):
 x,y,d=cen
 return loft(n,[[(x+(a-x)*u,y+(z-y)*u,d+(z-y)*.32*u+v-.54*(a-x)*u) for a,z in outline] for u,v in levels],m,c,be,True,mir)
head=mass('Cheek planes',[(0,224,39,5,6),(0,226,39,17,18),(0,232,40,30,30),(0,244,41,41,39),(0,258,43,48,45),(0,272,46,53,49),(0,281,47,53,51),(0,289,47,48,50),(0,298,47,38,43),(0,309,50,29,37),(0,316,55,17,30),(0,319,57,6,15)],plum,H,N=36)
mass('Pear torso',[(0,274,18,16,15),(0,296,9,32,28),(0,322,-3,40,36),(0,345,-13,40,36),(0,362,-20,31,30),(0,373,-27,19,21),(0,376,-30,6,8)],plum)
mass('Tail keel',[(0,353,-38,12,13),(0,372,-50,22,15),(0,388,-65,18,14),(0,407,-82,10,8),(0,422,-92,1,1)],plum,N=10)
mass('Hind fins',[(27,347,-31,7,9),(32,357,-42,14,14),(42,369,-58,12,10),(54,378,-65,1,2)],plum,mir=True,N=12)
mass('Curled paws',[(31,311,16,5,6),(32,322,24,11,11),(32,338,33,14,14),(30,349,37,13,12),(29,354,39,7,7)],plum,mir=True,N=14)
mass('Thumb curl',[(28,328,43,4,5),(27,334,45,9,8),(26,344,46,10,8),(27,352,44,7,5),(29,354,42,4,3)],plum,mir=True,N=12)
ear=[(20,251),(15,234),(16,218),(22,204),(37,186),(63,158),(67,185),(71,210),(69,230),(62,243),(48,254),(34,259)]
leaf('Pinna shell',ear,(43,216,31),[(.14,-27),(.59,-20),(.88,-11),(1,3),(.95,11),(.78,15),(.71,13),(.61,6),(.23,4)],plum,A)
leaf('Concha',ear,(43,216,31),[(.68,9),(.662,12.6),(.52,9.5),(.24,7.8)],rose,A)
leaf('Fold',[(32,231),(36,209),(53,229),(44,239)],(42,228,36.0),[(.96,2),(1,11.6),(.28,12.2)],fold,A,be=.24)
# Frame and three tensioned patches share boundary curves.
shoulder=(29,294,3);fork=(91,260,-11);bend=(109,213,-4);wrist=(114,188,10)
lead=[wrist,(149,163,15),(187,151,-3),(244,175,-58),(257,191,-79)]
diag=[bend,(148,233,-43),(204,275,-103),(220,304,-117)]
low=[fork,(107,287,-25),(130,329,-51),(133,350,-64)]
arm=[shoulder,(50,285,-4),(78,271,-12),fork]
spine('Humerus',arm,[12,10,10]);spine('Radius',[fork,(99,248,-19),bend,wrist],[12,11,10,10])
spine('Arch',lead,[10,10,9,7,4,1]);spine('Finger I',diag,[8,7,5,2.9,1.1]);spine('Finger II',low,[10,7,5,3,1.2])
mass('Carpal ridge',[(91,248,-11,4,4),(91,253,-11,11,11),(91,261,-11,11.7,11.7),(91,269,-11,7,7),(91,271,-11,3,3)],rib,W,True,10)
spine('Thumb',[wrist,(107,183,13),(90,180,16)],[8,10,7,1],thumb,N=10)
def sail(i,u,v):
 a,z,control,root=[(lead,diag,(185,205,-116),[wrist,bend]),(diag,low,(148,270,-90),[bend,fork]),(low,[shoulder,(25,322,-8),(26,354,-25)],(90,301,-38),list(reversed(arm)))][i]
 p=curve(a,u).lerp(curve(z,u),v)
 p+=(curve(root,v)-V(a[0]).lerp(V(z[0]),v))*(1-u)
 p+=(curve([a[-1],control,z[-1]],v)-V(a[-1]).lerp(V(z[-1]),v))*u**2
 p.z-=sin(pi*v)*sin(pi*u)*8
 return p
def panel(i,m):
 N=32;M=24;k=(N+1)*(M+1);vs=[];uv=[];fs=[]
 for h in [-1,1]:
  for x in range(N+1):
   for y in range(M+1):
    u=x/N;v=y/M;p=sail(i,u,v);p.z+=h*.94;vs.append(p);uv.append((u,v))
 for x in range(N):
  for y in range(M):
   j=x*(M+1)+y;t=j+M+1
   for q in [0,k]:fs.append((j+q,j+1+q,t+1+q,t+q))
 for arr in [list(range(M+1)),list(range(k-M-1,k)),list(range(0,k,M+1)),list(range(M,k,M+1))]:
  for a,z in zip(arr,arr[1:]):fs.append((a,z,z+k,a+k))
 return geom('Web '+str(i+1),vs,fs,m,W,0,True,True,uv)
sails=[panel(i,rose) for i in range(3)]

views=['Hero','Front','Side','RearQuarter','Back','Top']
boxes=[(13,145,509,419),(517,151,1046,425),(1130,130,1444,428),(8,588,497,855),(493,585,1022,855),(1017,600,1536,846)]
sheet=Image.open(D.parents[1]/'concepts/NeonBat-Turnaround.png')
cams={}
for n,box,angle,w in zip(views,boxes,[-23,0,-90,-154,180,0],[520,546,322,536,550,550]):
 im=sheet.crop(box);file=Q/(n+'Guide.png');im.save(file)
 o=b.data.objects.new(n+' • Guide',None);Ref.objects.link(o);o.empty_display_type='IMAGE';o.data=b.data.images.load(str(file));o.data.pack();o.empty_display_size=im.width*K
 cam=b.data.objects.new(n,b.data.cameras.new(n));C.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=w*K;cams[n]=cam
 target=V(pt((0,291,-8)))
 direction=V((sin(math.radians(angle)),-cos(math.radians(angle)),0)) if n!='Top' else V((0,-.0001,1))
 if n=='Hero':target.x=-.095
 if n=='Side':target.y=.064
 if n=='RearQuarter':target.x=.114
 if n=='Top':target.y=.073
 cam.location=target+direction*3;cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
 if n=='Hero':cam.rotation_euler.rotate_axis('Z',-.031)

 o.rotation_euler=cam.rotation_euler;o.location=target-direction*.6
Ref.hide_viewport=True;Ref.hide_render=True
s.world=b.data.worlds.new('Sky');s.world.color=(.32,.29,.41)
for n,pos,power,size,h in [('Key',(-1.15,-1.65,1.95),68,1.54,'fff2ec'),('Fill',(1.25,-1.4,.82),23,1.2,'f7ecff'),('Rim',(0,.9,1.72),39,1.2,'d3b7ff')]:
 o=b.data.objects.new(n,b.data.lights.new(n,'AREA'));L.objects.link(o);o.location=pos;o.rotation_euler=(V(pt((0,280,0)))-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.size=size;o.data.color=col(h)[:3]
s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=4
pr=b.context.preferences.addons['cycles'].preferences;pr.compute_device_type='CUDA';pr.get_devices()
for dev in pr.devices:dev.use=dev.type=='CUDA'
s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.render.image_settings.color_mode='RGBA'
s.render.use_persistent_data=True
def render(n,key,w=560,samples=4):
 s.camera=cams[n];s.render.resolution_x=w;s.render.resolution_y=round(w*(.96 if n=='Side' else .61));s.render.resolution_percentage=100;s.cycles.samples=samples
 s.render.filepath=str(key)+'.png';b.ops.render.render(write_still=True)
def white(file):
 im=Image.open(file).convert('RGBA');bg=Image.new('RGB',im.size,'white');bg.paste(im,(0,0),im);return bg
def compare(prefix):
 page=Image.new('RGB',(1620,650),'white')
 for i,n in enumerate(['Front','Hero']):
  model=white(Q/(prefix+n+'.png'));ref=white(Q/(n+'Guide.png'))
  def fit(im):
   a=np.asarray(im);y,x=np.where((a[:,:,1]<224)&(a[:,:,0]<254))
   im=im.crop((int(min(x)),int(min(y)),int(max(x)+1),int(max(y)+1)));im.thumbnail((515,304))
   t=Image.new('RGB',(540,325),'white');t.paste(im,((540-im.width)//2,(325-im.height)//2));return t
  a,z=fit(ref),fit(model)
  for j,t in enumerate([a,z,Image.blend(a,z,.5)]):page.paste(t,(540*j,325*i))
 page.save(Q/(prefix+'Compare.png'));page.thumbnail((930,430));page.save(Q/(prefix+'Small.png'))
clay=mat('Porcelain','a59ca9');black=mat('Silhouette','000000');black.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
layer=b.context.view_layer
if 'block' in sys.argv:
 for prefix,shader in [('Shape',black),('Clay',clay)]:
  layer.material_override=shader
  for n in ['Front','Hero']:render(n,Q/(prefix+n))
  compare(prefix)
 sys.exit()

# Profile the visible skin from its original cross sections.
def skin(o):
 rows={}
 for v in o.data.vertices:
  x,y,z=v.co;rows.setdefault(round(460-z/K),[]).append((x/K,-y/K))
 data=[]
 for y,pts in sorted(rows.items()):
  x,d=zip(*pts);data.append((y,max(x),min(d),max(d)))
 Y,X,B,F=zip(*data)
 def surface(x,y):
  r,lo,hi=[np.interp(y,Y,a) for a in (X,B,F)]
  return (lo+hi+(hi-lo)*sqrt(max(0,1-(x/r)**2)))/2
 return surface
face=skin(head);chest=skin(b.data.objects['Pear torso'])
def patch(n,cont,center,rings,depth,m,c=E,mirror=False,be=.29,sm=True):
 x,y=center
 rows=[]
 for scale,h in rings:
  pts=[(x+scale*(u-x),y+scale*(v-y)) for u,v in cont]
  rows.append([(a,z,depth(a,z)+h) for a,z in pts])
 return loft(n,rows,m,c,be,sm,mirror)
def oval(x,y,r,h,sl=0):return [(x+r*a,y+h*z+sl*a) for a,z in circ(28)]
def dome(n,cont,cen,m,d,th,mirror=True):
 depth=face if cen[0]==0 else lambda x,y:.53*face(x,y)+.47*(face(27,268)-.48*(x-27)+.21*(y-268))
 return patch(n,cont,cen,[(.9,d-6),(1,d),(.93,d+th*.39),(.74,d+th*.74),(.44,d+th*.93),(.12,d+th)],depth,m,E,mirror,.12)
blackeye=mat('Obsidian pupil','090310',.15);iris=mat('Iris light','ff60f5', .19,.32,'6c0046')
whiteeye=mat('Eye glint','ffffff',.14,1.3);lip=mat('Lip','230c24');mouth=mat('Grape interior','871434',.57,0,'350521');tng=mat('Coral','ff859a',.39,.28,'d32c55');ivory=mat('Milk','ffe0c8',.31,.19,'fff9ef')
eye=[(12,273),(15,264),(23,256),(31,251),(36,252),(40,258),(41,268),(39,276),(34,281),(26,282),(19,281),(14,278)]
dome('Orbital rim',eye,(27,268),dark,-1,5)
dome('Magenta iris',oval(27,268,11.4,12.3,-2),(27,268),iris,2,4.4)
dome('Pupil',oval(25.4,265.2,9.1,10.4,-1.4),(24.5,266.3),blackeye,5,3)
dome('Glint',oval(27.9,261.8,3.5,3.55),(27.9,261.8),whiteeye,7.3,1.5)
dome('Pinlight',oval(19,272,1,1),(19,272),whiteeye,7.1,1)
spine('Upper lid',[(12,272,94),(16,261,92),(30,249,81),(36,253,74)],[1.35,2.5,2,1],dark,E,N=16)
brow=[(10,273),(14,260),(23,252),(34,247),(39,251),(31,252),(22,258),(15,266)]
patch('Brow plane',brow,(24,255),[(1,-5),(1,.46),(.81,2.4)],face,plum,E,True,.65)
patch('Violet kite',[(0,224.5),(10,226.5),(15,230),(11,237),(0,251),(-11,237),(-15,230),(-10,226.5)],(0,234),[(1,-3),(1,1.3),(.65,2.4),(.07,3)],face,lav,H,False,.28,False)
dome('Muzzle',[(-30,287),(-22,281),(-10,275),(0,273),(10,275),(22,281),(30,287),(20,291),(0,295),(-20,291)],(0,284),mat('Cheeks','4d2d62',h2='683b79'),-1.8,8.5,False)
dome('Nose',[(-8,280),(-6,277),(0,276),(6,277),(8,280),(2,285),(0,286),(-2,285)],(0,280),blackeye,6.3,5,False)
# Cut a smile volume, then fit a lining behind its rim.
grin=[(-27,287),(-17,289),(0,290),(17,289),(27,287),(24,297),(19,305),(10,311),(0,314),(-10,311),(-19,305),(-24,297)]
cut=loft('Smile cutter',[[(x,y,d) for x,y in grin] for d in (59,124)],mouth,E)
cut.hide_render=True;cut.hide_set(True);cut.display_type='WIRE'
for o in [head,b.data.objects['Muzzle']]:
 o.data.materials.append(mouth)
 mod=o.modifiers.new('Smile','BOOLEAN');mod.object=cut;mod.operation='DIFFERENCE';mod.material_mode='TRANSFER'
patch('Mouth lining',grin,(0,299),[(1.1,-14),(1.05,-3),(.92,-4),(.68,-10),(.25,-16)],face,mouth)
patch('Tongue',[(-15,306),(-13,298),(-7,296),(0,298),(7,296),(13,298),(15,306),(10,311),(0,313),(-10,311)],(0,305),[(1,-9),(1,-1.7),(.63,1),(.3,1.35)],face,tng)
mass('Canines',[(16,287,96,5.6,5),(16,291,96,5.1,4.4),(15,296,96,3.4,3),(14,301,95,1,1)],ivory,E,True,12)
def sash(n,lo,hi,m,deep=1):
 rows=[]
 for j in range(11):
  t=j/10;r=lo[2]*(1-t)+hi[2]*t
  pts=[]
  for i in range(17):
   x=i/8-1;y=(lo[0]-lo[1]*x*x)*(1-t)+(hi[0]-hi[1]*x*x)*t
   pts.append((x*r,y,chest(x*r,y)+deep))
  rows.append(pts+[(x,y,d-4) for x,y,d in reversed(pts)])
 return loft(n,rows,m,G,.28)
sash('Throat bib',(305,2,22),(344,10,27),bib)
sash('Belly chevron',(344,10,27),(367,10,22),belly,1.2)
for j in [0,1]:
 patch('Mantle '+str(j),[(0,301+j*24),(24-j*4,317+j*24),(26-j*4,339+j*23),(0,329+j*24),(-26+j*4,339+j*23),(-24+j*4,317+j*24)],(0,323+j*24),[(1,7),(1,-1),(.45,-4)],lambda x,y:2*np.interp(y,[296,322,345,362,373],[9,-3,-13,-20,-27])-chest(x,y),plum,G,False,.7,False)
for i,obj in enumerate(sails):
 # Integrate arc length back from the scallop, then paint the streak in panel UVs.
 coords=np.array([v.co[:] for v in obj.data.vertices[:825]]).reshape(33,25,3)/K
 dist=np.linalg.norm(np.diff(coords,axis=0),axis=-1)
 print('panel',i,dist.min(),dist.max(),flush=True)
 grid=np.vstack([np.cumsum(dist[::-1],axis=0)[::-1],np.zeros(25)])
 N=512;v,u=np.mgrid[0:N,0:N]/(N-1)
 x=u*32;y=v*24;a=x.astype(int).clip(0,31);z=y.astype(int).clip(0,23)
 def row(g):return grid[g,z]*(1-y+z)+grid[g,z+1]*(y-z)
 d=row(a)*(1-x+a)+row(a+1)*(x-a)
 w=np.clip((1-d/[107,93,65][i]),0,1)**1.38
 streak=np.clip((.026*(1-d/37)-abs(v-[.40,.545,.53][i]+.0008*d))*430,0,1)
 heat=np.clip(.87*np.exp(-d/14)+.09*w+streak,0,1)
 colors=np.array([col(h)[:3] for h in ['561446','b824a2','d126c8','ff47eb']])
 rgb=np.stack([np.interp(w,[0,.23,.57,1],k) for k in colors.T],-1)
 rgb=rgb*(1-streak[:,:,None])+np.array([1,.65,1])*streak[:,:,None]
 m=mat('Silk '+str(i+1),'bb33cc');obj.data.materials[0]=m;nt=m.node_tree;p=nt.nodes['Principled BSDF']
 for j,pixels in enumerate([rgb,np.repeat(heat[:,:,None],3,axis=2)]):
  im=b.data.images.new(('Web light ' if j else 'Web pigment ')+str(i+1),N,N,float_buffer=False,alpha=False)
  im.colorspace_settings.name='Non-Color' if j else 'sRGB'
  px=pixels if j else np.where(pixels<=.0031308,pixels*12.92,1.055*pixels**(1/2.4)-.055)
  im.pixels.foreach_set(np.dstack((px,np.ones_like(w))).astype('f').ravel());im.pack()
  node=nt.nodes.new('ShaderNodeTexImage');node.image=im;node.extension='EXTEND';node.location=(-680,230-j*360)
  if not j:
   for key in ['Base Color','Emission Color']:nt.links.new(node.outputs[0],p.inputs[key])
  else:
   mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=.65;mult.location=(-320,-260);nt.links.new(node.outputs[0],mult.inputs[0]);nt.links.new(mult.outputs[0],p.inputs['Emission Strength'])

def mark(i,x,y,r,h,angle):
 def dep(x,y):
  q=V((.48,.4))
  for j in range(8):
   p=sail(i,*q);a=(sail(i,q.x+.001,q.y)-p)*1000;b1=(sail(i,q.x,q.y+.001)-p)*1000
   q+=V(np.linalg.solve([[a.x,b1.x],[a.y,b1.y]],[x-p.x,y-p.y]))
  assert 0<min(q) and max(q)<1,(i,q)
  return p.z
 shape=[]
 for u,v in [(1,1),(-1,1),(-1,-1),(1,-1)]:
  for a,z in [(u,v),(0,v)] if u==v else [(u,v),(u,0)]:
   shape.append((x+r*a*cos(angle)-h*z*sin(angle),y+r*a*sin(angle)+h*z*cos(angle)))
 for side in [-1,1]:
  if i:
   patch('Pulse bar',shape,(x,y),[(1,-.1),(1,side*2.85),(.84,side*3.95)],dep,sig,W,True,.6)
  else:
   vs=[(x+(a-x)*k,y+(z-y)*k,dep(x+(a-x)*k,y+(z-y)*k)+side*d) for k,d in [(1,.12),(1,5.6),(.45,5.6),(.45,.12)] for a,z in shape]
   fs=[(j*8+t,j*8+(t+1)%8,((j+1)%4)*8+(t+1)%8,((j+1)%4)*8+t) for j in range(4) for t in range(8)]
   geom('Pulse ring',vs,fs,sig,W,1.46,False,True)
mark(0,151,206,12.6,12.6,.16)
mark(1,139,282,8,12,-.56)
def gallery(prefix):
 for n in views:render(n,Q/(prefix+n))
 compare(prefix)
 page=Image.new('RGB',(1200,538),'white')
 for i,n in enumerate(views):
  im=white(Q/(prefix+n+'.png'));im.thumbnail((400,268));page.paste(im,(400*(i%3)+(400-im.width)//2,269*(i//3)))
 page.save(Q/(prefix+'Gallery.png'))
if 'look' in sys.argv:
 gallery('Look')
 s.view_settings.view_transform='AgX';render('Hero',Q/'AgX');sys.exit()
# Final asset diagnostics. The thin folded return faces sample the rim texels.
for o in sails:
 me=o.data;uv=me.uv_layers.active.data
 for f in me.polygons:
  if f.index>=1536:
   for l in f.loop_indices:
    v=me.loops[l].vertex_index
    if v>=825:
     a=uv[l].uv
     a.x=a.x*.996+.002;a.y=a.y*.996+.002
  a,z,t=[uv[l].uv for l in f.loop_indices[:3]]
  assert abs((z-a).cross(t-a))>1e-9,(o.name,f.index)
 coords=np.array([v.co[:] for v in me.vertices[:825]]).reshape(33,25,3)/K
 g=np.cross(np.diff(coords,axis=0)[:,:-1],np.diff(coords,axis=1)[:-1])
 assert g[:,:,1].min()>0
 print('Jacobian',o.name,g[:,:,1].min(),g[:,:,1].max(),flush=True)
# Assign non-overlapping construction UVs to the untextured plum forms.
b.ops.object.select_all(action='DESELECT')
for o in s.objects:
 if o.type=='MESH' and o not in sails and o!=cut:o.select_set(True)
b.context.view_layer.objects.active=head
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.uv.smart_project(angle_limit=1.1,island_margin=.003);b.ops.object.mode_set(mode='OBJECT');b.ops.object.select_all(action='DESELECT')
def check():
 dg=b.context.evaluated_depsgraph_get()
 tris=0
 for o in s.objects:
  if o.type!='MESH' or o.hide_render:continue
  me=o.evaluated_get(dg).data;bm=bmesh.new();bm.from_mesh(me)
  bad=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges)
  if bad or bm.calc_volume(signed=True)<=0:print('Check normals',o.name,bad,bm.calc_volume(signed=True),flush=True)
  tris+=sum(len(f.vertices)-2 for f in me.polygons);bm.free()
 print('Total triangles',tris,flush=True)
check()
if 'qa' in sys.argv:
 for name,m in [('ClayFinal',clay),('Outline',black)]:
  layer.material_override=m
  for n in ['Front','Hero']:render(n,Q/(name+n),700)
  compare(name)
 layer.material_override=None
 for n in ['Front','Hero','Side','Back','Top','RearQuarter']:render(n,Q/('Review'+n),760)
 compare('Review')
 for m in list(b.data.materials):
  if not m.use_nodes:continue
  nt=m.node_tree;p=nt.nodes.get('Principled BSDF')
  if p is None:continue
  em=nt.nodes.new('ShaderNodeEmission');base=p.inputs['Base Color']
  if base.is_linked:nt.links.new(base.links[0].from_socket,em.inputs[0])
  else:em.inputs[0].default_value=base.default_value
  nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs[0])
 render('Hero',Q/'Unlit',860,3)
 wire=mat('Wire','1c1027');nt=wire.node_tree;w=nt.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.68
 mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=col('efeaf8');mix.inputs[2].default_value=col('190826');nt.links.new(w.outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],nt.nodes['Principled BSDF'].inputs[0]);layer.material_override=wire
 render('Hero',Q/'Wire',1420,6);sys.exit()
# Keep a matte shadow receiver in a separate collection and capture it independently.
studio=coll('09 • Shadow receiver')
b.ops.mesh.primitive_plane_add(size=8,location=(0,0,0))
floor=b.context.object;floor.name='Matte ground'
for c in list(floor.users_collection):c.objects.unlink(floor)
studio.objects.link(floor);floor.data.materials.append(mat('Cool white','e1e8ff',.95));floor.is_shadow_catcher=True
s.camera=cams['Hero'];s.render.resolution_x=2048;s.render.resolution_y=1249;s.render.resolution_percentage=100
s.render.filepath='//../renders/NeonBat_Hero.png';s.cycles.samples=32;s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.042
floor.hide_render=True;floor.hide_set(True);b.ops.object.select_all(action='DESELECT')
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.type='MATERIAL'
s['View notes']='Front and three-quarter share the same swept wings. The side is a true profile. The top view shows physical ear thickness and sweep. Render the receiver separately.'
b.ops.wm.save_as_mainfile(filepath=str(P/'NeonBat_Master.blend'))
if 'final' in sys.argv:
 for n in views:render(n,R/('NeonBat_'+n),2048 if n=='Hero' else 1280,32 if n=='Hero' else 16)
else:
 render('Hero',Q/'FoldTest',660);render('Side',Q/'SideTest',480);sys.exit()
floor.hide_render=False;floor.hide_set(False)
for o in s.objects:
 if o.type=='MESH' and o!=floor:o.visible_camera=False
cams['Top'].data.ortho_scale=2.85
render('Top',Q/'Shadow',700,8)

