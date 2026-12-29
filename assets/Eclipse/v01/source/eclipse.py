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
def pt(p):return (p[0]*K,-p[2]*K,(474-p[1])*K)
def coll(n):
 a=b.data.collections.new(n);s.collection.children.link(a);return a
G,H,W,E,A,L,C,Ref=[coll(i) for i in ['01 • Body','02 • Skull','03 • Flight surfaces','04 • Expression','05 • Markings','06 • Softboxes','07 • Orthographic','08 • Guides']]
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
def patch(n,cont,center,rings,depth,m,c=E,mirror=False,be=.29,sm=True):
 x,y=center
 rows=[]
 for scale,h in rings:
  pts=[(x+scale*(u-x),y+scale*(v-y)) for u,v in cont]
  rows.append([(a,z,depth(a,z)+h) for a,z in pts])
 return loft(n,rows,m,c,be,sm,mirror)
def oval(x,y,r,h,sl=0):return [(x+r*a,y+h*z+sl*a) for a,z in circ(28)]
phase=sys.argv[-1]
base=mat('Black orchid','21112f',.5,0,'492866');muscle=mat('Haunch','29143e',.46,0,'633983')
toeMat=mat("Amethyst","623176",.42,0,"c67bd4");steel=mat('Ridge','301744',.43,0,'795095');bone=mat('Porcelain sabers','f998de',.33,.1,'ffedf9')
def barrel(n,rows,m,c=G,N=16):
 return loft(n,[[(r*u,y+h*z,d) for u,z in circ(N)] for d,y,r,h in rows],m,c,1)
barrel('Rib cage',[(-129,357,22,26),(-106,352,52,46),(-72,348,63,56),(-35,346,58,49),(0,345,55,48),(32,345,68,57),(62,343,77,64),(88,339,72,63),(117,332,61,56),(143,327,53,47),(163,328,42,35)],base)
barrel('Skull',[(106,310,32,36),(128,308,51,52),(145,310,60,55),(165,315,57,52),(184,320,50,41),(197,329,39,27),(207,338,32,14)],base,H,24)
mass('Mandible',[(0,344,150,38,30),(0,366,154,38,19),(0,386,173,29,22),(0,398,187,24,20),(0,402,191,14,15)],base,H)
mass('Ear',[(72,255,132,1,1),(64,270,134,10,12),(57,291,139,14,14),(48,307,147,17,14),(43,313,147,11,10)],muscle,H,True,9)
mass('Crown',[(0,237,150,1,1),(0,250,154,10,15),(0,270,161,14,20),(0,282,172,12,20),(0,299,188,1,20)],steel,H,N=8)
cheek=[(33,330),(45,324),(71,337),(57,364),(26,388),(41,365),(46,344),(25,333)]
patch('Zygomatic plane',cheek,(47,343),[(.85,-32),(1,-15),(.97,3),(.67,5),(.23,6)],lambda x,y:202-1.15*(x-32)-.5*(y-337),mat('Lavender','513064',.48,0,'ab86be'),H,True,2,False)
mass('Saber',[(26,342,204,11,11),(26,354,211,12,12),(26,372,214,10,11),(25,397,208,7,8),(24,423,201,3.9,4),(22,439,194,.8,1)],bone,E,True,14)
mass('Deltoid',[(59,286,49,12,22),(66,292,53,26,33),(73,309,57,35,41),(78,331,60,37,44),(81,351,63,35,39),(87,377,52,28,31),(91,395,62,23,25)],muscle,G,True,14)
mass('Forearm',[(86,352,58,19,24),(91,373,53,27,35),(97,390,67,30,40),(102,411,93,27,38),(106,437,128,23,32),(108,455,143,21,26)],base,G,True,14)
mass('Thigh',[(49,297,-64,14,19),(57,303,-68,28,36),(63,318,-71,39,48),(67,345,-77,42,51),(69,371,-87,39,49),(71,391,-100,32,45),(73,405,-109,22,33),(74,409,-115,14,21)],muscle,G,True,14)
mass('Hock',[(73,365,-105,18,24),(74,384,-122,24,32),(76,400,-139,23,30),(78,417,-151,19,25),(79,445,-158,18,24),(80,458,-153,20,24)],base,G,True,12)
for tag,x,d,w in [('Fore',109,143,42),('Hind',80,-151,36)]:
 mass(tag+' pad',[(x,432,d-2,w*.41,21),(x,438,d,w*.8,34),(x,451,d,w,40),(x,467,d,w,43),(x,474,d,w*.96,42)],base,G,True,18)
 for j in (-1,0,1):
  a=x+j*w*.576;z=d+31-abs(j)*5
  mass(tag+' toe',[(a,438,z-7,w*.11,6),(a,442,z,w*.21,12),(a,453,z+5,w*.246,14),(a,471,z+6,w*.25,15),(a,474,z+6,w*.23,14)],toeMat,G,True,12)
def tube(n,points,radii,m,c,mir=False,N=14):
 rows=[]
 for i,p in enumerate(points):
  t=(points[min(i+1,len(points)-1)]-points[max(i-1,0)]).normalized()
  a=t.cross(V((0,0,1)) if mir else V((1,0,0))).normalized();h=a.cross(t).normalized()
  rows.append([p+(a*x+h*y)*radii[i] for x,y in circ(N)])
 return loft(n,rows,m,c,.32,True,mir)
tail=[]
for path in [[(0,345,-82),(0,345,-155),(20,376,-198),(26,347,-219)],[(26,347,-219),(29,334,-238),(30,297,-235),(29,280,-213)],[(29,280,-213),(28,254,-197),(23,254,-160),(17,271,-130)]]:
 tail.extend(curve(path,i/16) for i in range(16))
tail.append(V(path[-1]))
tailobj=tube('Tail hook',tail,np.interp(range(49),[0,9,18,29,36,42,47,48],[21,20,18,19,18,14,4,1.3]),base,G,N=18)
root=(46,305,50);wrist=(38,191,58)
shaft=[root,(31,274,49),(16,221,57),wrist]
lead=[wrist,(64,139,30),(123,128,22),(163,155,21),(180,179,29)]
finger=[wrist,(75,193,48),(114,219,43),(130,245,38)]
inner=[wrist,(51,212,51),(79,261,46),(88,286,39)]
for n,path,r in [('Root',shaft,[15,14,11,12]),('Lancet',lead,[12,11,9,6,1.25]),('Radial',finger,[8,7,5,1]),('Ulnar',inner,[7,6,4,1]),('Hook',[wrist,(21,198,68),(12,213,74)],[10,10,7,1])]:
 spine(n,path,r,rib,W,22)
def sail(i,u,v):
 a,z,ctrl=[(lead,finger,(95,151,29)),(finger,inner,(89,228,36)),(inner,list(reversed(shaft)),(62,265,43))][i]
 p=curve(a,u).lerp(curve(z,u),v)
 p+=(curve([a[-1],ctrl,z[-1]],v)-V(a[-1]).lerp(V(z[-1]),v))*u**2
 p.z-=sin(pi*v)*sin(pi*u)*6
 return p
def panel(i,m):
 N=32;M=24;k=(N+1)*(M+1);vs=[];uv=[];fs=[]
 for h in [-1,1]:
  for x in range(N+1):
   for y in range(M+1):
    u=.079+.921*x/N;v=y/M;p=sail(i,u,v);p.z+=h*.94;vs.append(p);uv.append((x/N,v))
 for x in range(N):
  for y in range(M):
   j=x*(M+1)+y;t=j+M+1
   for q in [0,k]:fs.append((j+q,j+1+q,t+1+q,t+q))
 for arr in [list(range(M+1)),list(range(k-M-1,k)),list(range(0,k,M+1)),list(range(M,k,M+1))]:
  for a,z in zip(arr,arr[1:]):fs.append((a,z,z+k,a+k))
 return geom('Web '+str(i+1),vs,fs,m,W,0,True,True,uv)
sails=[panel(i,rose) for i in range(3)]
views=['Hero','Front','Side','RearQuarter','Back','Top']
boxes=[(83,121,492,476),(560,125,945,475),(1014,124,1504,476),(53,565,495,936),(563,567,952,935),(1032,540,1480,944)]
sheet=Image.open(D.parents[1]/'concepts/Eclipse-Turnaround.png');cams={}
for n,box,angle,w in zip(views,boxes,[38,0,90,137,180,0],[520,394,558,560,394,607]):
 im=sheet.crop(box);file=Q/(n+'Guide.png');im.save(file)
 o=b.data.objects.new(n+' • Guide',None);Ref.objects.link(o);o.empty_display_type='IMAGE';o.data=b.data.images.load(str(file));o.data.pack();o.empty_display_size=im.width*K
 cam=b.data.objects.new(n,b.data.cameras.new(n));C.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=w*K;cams[n]=cam
 target=V(pt((0,305,15 if n=="Hero" else 18 if n in ("Side","Top") else -4)))
 direction=V((sin(math.radians(angle)),-cos(math.radians(angle)),.045 if n in ['Hero','RearQuarter'] else .018)) if n!='Top' else V((0,.0001,1))
 cam.location=target+direction*3;cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
 if n=="Top":cam.rotation_euler.rotate_axis("Z",pi)
 o.rotation_euler=cam.rotation_euler;o.location=target-direction*.6
Ref.hide_viewport=True;Ref.hide_render=True
s.world=b.data.worlds.new('Sky');s.world.color=(.32,.29,.41)
for n,pos,power,size,h in [('Key',(-1.15,-1.65,1.95),68,1.54,'fff2ec'),('Fill',(1.25,-1.4,.82),23,1.2,'f7ecff'),('Rim',(0,.9,1.72),39,1.2,'d3b7ff')]:
 o=b.data.objects.new(n,b.data.lights.new(n,'AREA'));L.objects.link(o);o.location=pos;o.rotation_euler=(V(pt((0,280,0)))-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.size=size;o.data.color=col(h)[:3]
s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=4
pr=b.context.preferences.addons['cycles'].preferences;pr.compute_device_type='CUDA';pr.get_devices()
for dev in pr.devices:dev.use=dev.type=='CUDA'
s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.render.image_settings.color_mode='RGBA'
s.render.use_persistent_data=True
def render(n,key,w=560,samples=4):
 s.camera=cams[n];s.render.resolution_x=w;s.render.resolution_y=round(w*(.76 if n=='Side' else 1 if n in ['Front','Back','Top'] else .86));s.render.resolution_percentage=100;s.cycles.samples=samples
 s.render.filepath=str(key)+'.png';b.ops.render.render(write_still=True)
def white(file):
 im=Image.open(file).convert('RGBA');bg=Image.new('RGB',im.size,'white');bg.paste(im,(0,0),im);return bg
clay=mat('Porcelain','a59ca9');black=mat('Silhouette','000000');black.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
layer=b.context.view_layer
# One fixed flight gesture, with a fore-aft sweep on opposite wrists.
def pose():
 for o in W.objects:
  if o.type!='MESH':continue
  b.context.view_layer.objects.active=o
  for m in list(o.modifiers):
   if m.type=='MIRROR':b.ops.object.modifier_apply(modifier=m.name)
  o.shape_key_add(name='Symmetric')
  flight=o.shape_key_add(name='Flight');flight.value=1
  for v in flight.data:
   x=v.co.x/K;y=474-v.co.z/K
   v.co.y+=K*(x*.48+max(0,70-abs(x))*.25+(y-205)*.42)*min(1,max(0,(305-y)/92))
def comp(prefix):
 page=Image.new('RGB',(1320,990),'white')
 for i,n in enumerate(['Hero','Front','Side']):
  def fit(a):
   ar=np.asarray(a);y,x=np.where(ar[:,:,1]<168)
   im=a.crop((min(x),min(y),max(x)+1,max(y)+1));im=im.resize((round(im.width*298/im.height),298))
   t=Image.new('RGB',(440,330),'white');t.paste(im,((440-im.width)//2,15));return t
  a,z=fit(white(Q/(n+'Guide.png'))),fit(white(Q/(prefix+n+'.png')))
  for j,img in enumerate([a,z,Image.blend(a,z,.5)]):page.paste(img,(j*440,i*330))
 page.save(Q/(prefix+'Compare.png'));page.thumbnail((880,660));page.save(Q/(prefix+'Small.png'))
def trio(name,m):
 layer.material_override=m
 for n in ['Hero','Front','Side']:render(n,Q/(name+n),480)
 comp(name)
if phase=='block':pose();trio('Shape',black);sys.exit()
wine=mat('Palate','2c041e');gum=mat('Gums','721842');tongue=mat('Tongue','df63af',.38)
onyx=mat('Obsidian','10091c',.34);fang=mat('Ivory','ffcee6');light=mat('Electric iris','fa0aaf',.26,.56);glint=mat('Flare','fff0ff',.18,1.6)
flare=mat('Brow glaze','f62ccb',.32,.29,'ff83ff')
def relief(n,outline,center,depth,m,mir=True,h=5,bev=1,c=H):
 return patch(n,outline,center,[(.87,-10),(1,0),(.89,h*.53),(.53,h),(.13,h*1.08)],depth,m,c,mir,bev,False)
def browdepth(x,y):return 223-.79*x+.20*(y-315)
relief('Orbital mask',[(5,321),(20,303),(49,296),(39,323),(25,333),(13,331)],(26,318),browdepth,onyx,h=3)
relief('Iris',[(11,324),(18,318),(35,310),(33,323),(25,329),(17,329)],(23,320),lambda x,y:browdepth(x,y)+4,light,h=3,bev=.5,c=E)
relief('Pupil flare',oval(23,322,2.45,2.55,-.9),(21,321),lambda x,y:browdepth(x,y)+8.1,glint,h=.75,bev=.18,c=E)
browline=[(1,311),(11,294),(34,277),(55,283),(49,298),(16,322),(6,323)]
relief('Brow arch',browline,(24,301),lambda x,y:browdepth(x,y)+2,steel,h=11)
relief('Brow light',[(6,311),(14,298),(32,286),(48,290),(34,300),(13,318),(8,318)],(23,302),lambda x,y:browdepth(x,y)+12,flare,h=5,bev=.62,c=E)
relief('Ear bevel',[(69,259),(64,295),(51,307),(32,282)],(53,284),lambda x,y:192-.8*x,muscle,h=5)
relief('Ear well',[(66,264),(60,290),(54,296),(42,281)],(54,283),lambda x,y:198-.8*x,mat('Pinna','633272',.5,0,'d275d8'),h=2)
mass('Nasal bridge',[(0,291,182,5,6),(0,310,198,13,18),(0,325,206,20,23),(0,339,209,24,14),(0,347,207,12,11)],steel,H,N=12)
relief('Muzzle',[(-2,332),(22,328),(39,336),(43,348),(32,347),(17,355),(-2,353)],(20,342),lambda x,y:225-.53*x,mat('Smoke','684a82',.45,0,'9274ac'),h=6)
relief('Nose',[(-16,335),(-7,333),(0,335),(7,333),(16,335),(12,344),(0,352),(-12,344)],(0,340),lambda x,y:235-abs(x)*.17,onyx,False,5,.8)
# Hollow lower jaw and separate oral lining
def arc(n,m,y,d,w,r,h):
 pts=[V((w*cos(i*pi/18),y-h*sin(i*pi/18),d+29*sin(i*pi/18))) for i in range(19)]
 return tube(n,pts,[r]*19,m,H)
arc('Jaw rim',steel,363,166,31,6,-31)
arc('Gingiva',gum,361,168,27,4,-27)
relief('Throat',[(-32,345),(32,345),(28,370),(18,389),(0,395),(-18,389),(-28,370)],(0,362),lambda x,y:201-.32*abs(x)-.06*(y-364),wine,False,1)
relief('Tongue',oval(0,385,11,5),(0,385),lambda x,y:204-.1*abs(x),tongue,False,3)
for k in [4,11]:
 mass('Upper incisor',[(k,350,211,3.55,4),(k,355,211,3,3),(k,361,210,1,1)],fang,E,True,9)
mass('Lower incisor',[(9,379,207,.6,.6),(10,387,207,3,2),(10,390,207,3,3)],fang,E,True,9)
for i,(y,d,r) in enumerate([(261,118,16),(269,91,20),(274,58,20),(279,21,19),(284,-13,17),(291,-48,13)]):
 mass('Dorsal blade',[(0,y-7,d-19,1,2),(0,y+4,d-10,r*.61,18),(0,y+20,d,r,23),(0,y+45,d+3,r*.7,17)],steel,G,N=8)
barrel('Oral vault',[(155,357,26,16),(178,355,33,24),(194,354,34,25),(202,352,31,20),(207,349,27,12)],wine,H)
# Upper lip turns into the shadow beneath each cheek
lip=[V(p) for p in [(5,354,224),(16,354,217),(29,349,211),(37,347,205),(40,351,199),(39,361,192),(31,374,186),(23,382,183)]]
tube('Lip return',lip,[1.2,2,2.8,4,4.8,4,3,2],dark,H,True,10)
# Extend the facial wedge and tuck the jaw beneath the upper arcade
for ob in list(H.objects)+list(E.objects):
 if ob.type!='MESH' or ob.name.startswith('Dorsal'):continue
 for vert in ob.data.vertices:
  x,z,d=vert.co.x/K,474-vert.co.z/K,-vert.co.y/K
  f=max(0,min(1,(d-140)/76))
  reach=37*f+max(0,z-355)*.125*f
  if ob.name=='Saber':reach=37-(z-354)*.17
  if ob.name.startswith('Upper incisor'):reach=43
  vert.co.y-=reach*K
  if ob.name in ('Brow arch','Brow light','Orbital mask','Iris','Pupil flare'):vert.co.z-=K*3
  if ob.name=='Nose':vert.co.z-=K*2
  if ob.name=='Zygomatic plane':vert.co.y-=K*max(0,48-x)*.08
  if ob.name=='Throat':vert.co.y-=K*3
if phase=='face':
 for name in views[:3]:
  cam=cams[name];cam.data.ortho_scale=.92;cam.location+=V(pt((0,336,188)))-V(pt((0,305,15 if name=="Hero" else 18 if name=="Side" else -4)))
  render(name,Q/('Face'+name),375)
 sys.exit()
if phase in ("clay","paint"):pose()
if phase=='clay':trio('Clay',clay);sys.exit()
if phase=='paint':trio('Paint',None);sys.exit()
def image_map(n,px,mask):
 im=b.data.images.new(n,px.shape[1],px.shape[0],alpha=False);im.colorspace_settings.name='Non-Color' if mask else 'sRGB'
 if not mask:px=np.where(px<.0031308,12.92*px,1.055*px**(1/2.4)-.055)
 im.pixels.foreach_set(np.dstack((px,np.ones(px.shape[:2]))).astype('f').ravel());im.pack()
 return im
def paint(o,colors,w,glow,strength):
 m=mat(o.name+' • silk','451642',.44);o.data.materials[0]=m
 nt=m.node_tree;p=nt.nodes['Principled BSDF']
 pixels=np.stack([np.interp(w,[u for u,h in colors],c) for c in np.array([col(h)[:3] for u,h in colors]).T],-1)
 for mask in (0,1):
  nd=nt.nodes.new('ShaderNodeTexImage');nd.location=(-690,280-mask*360)
  nd.image=image_map(o.name+(' emission' if mask else ' pigment'),np.repeat(glow[:,:,None],3,axis=2) if mask else pixels,mask)
  if not mask:
   for key in ['Base Color','Emission Color']:nt.links.new(nd.outputs[0],p.inputs[key])
  else:
   mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=strength;mult.location=(-330,-270)
   nt.links.new(nd.outputs[0],mult.inputs[0]);nt.links.new(mult.outputs[0],p.inputs['Emission Strength'])
def grid(n):return np.mgrid[0:n,0:n]/(n-1)
def line(x,y,path):
 d=np.full_like(x,-10.)
 for (a,z,r),(c,h,q) in zip(path,path[1:]):
  t=np.clip(((x-a)*(c-a)+(y-z)*(h-z))/((a-c)**2+(h-z)**2),0,1)
  d=np.maximum(d,1-np.hypot(x-a-t*(c-a),y-z-t*(h-z))/np.maximum(.001,r+(q-r)*t))
 return np.clip(d*1.6+.14,0,1.55)
v,u=grid(512)
for i,o in enumerate(sails):
 a=np.array([p.co[:] for p in o.data.vertices[:825]]).reshape(33,25,3)
 def uvval(g):
  x=(u*32).astype(int).clip(0,31);y=(v*24).astype(int).clip(0,23)
  def row(k):return g[k,y]*(1-v*24+y)+g[k,y+1]*(v*24-y)
  return row(x)*(1-u*32+x)+row(x+1)*(u*32-x)
 x=uvval(a[:,:,0])/K;y=474-uvval(a[:,:,2])/K
 bright=np.maximum(u**2.1,.7*v*(1-v)*4*u)
 if i==0:design=line(x,y,[(131,185,.12),(96,174,2.6),(91,189,2.45),(106,198,2.5),(111,186,2.2),(104,184,1.6)])
 else:design=line(x,y,[(69,219,.05),(95,258,1.65)]) if i==1 else np.zeros_like(x)
 w=np.where(design>.03,.73+design*.22,bright*.71)
 paint(o,[(0,'511558'),(.27,'90218d'),(.55,'df31d6'),(.72,'ff50ee'),(.97,'ffa0fa'),(1.1,'ffe3ff')],w,np.maximum(design*.68,bright*.81),.82)
 # Close UV returns into the edge color
 me=o.data;uv=me.uv_layers.active.data
 for f in me.polygons[1536:]:
  for l in f.loop_indices:
   if me.loops[l].vertex_index>=825:uv[l].uv=uv[l].uv*.996+V((.002,.002))
def unwrap(o,n,values):
 me=o.data;uv=me.uv_layers.new(name='Flow').data
 for f in me.polygons:
  ring=[j%n for j in f.vertices];seam=max(ring)-min(ring)>n/2
  for l in f.loop_indices:
   k=me.loops[l].vertex_index;i=k%n;j=k//n
   if len(ring)>4:uv[l].uv=(.5+.045*cos(2*pi*i/n),(.052 if j==0 else .948)+.045*sin(2*pi*i/n))
   else:uv[l].uv=((n if seam and i==0 else i)/n,.1+.8*values[j])
def stripe(o,n,design,values=None):
 if values is None:values=np.linspace(0,1,len(o.data.vertices)//n)
 unwrap(o,n,values)
 bg=.07+.32*(1-v)+.09*np.cos(2*pi*(u-.05))
 paint(o,[(0,'1e1030'),(.26,'392053'),(.52,'653d86'),(.63,'a8149a'),(.8,'e929d7'),(.98,'fe64ef'),(1.16,'ffd4ff')],np.where(design>.04,.55+.36*design,bg),design*.58,.82)
t=np.clip((v-.1)/.8,0,1)
x=((.13-u+.5)%1-.5)*210
stripe(b.data.objects['Deltoid'],14,line(x,155*t,[(-40,102,.05),(-25,92,3.8),(-11,55,6.5),(20,60,5),(46,82,.05)]))
stripe(b.data.objects['Thigh'],14,line(((.045-u+.5)%1-.5)*249,156*t,[(6,99,.1),(-16,87,5),(-22,68,4.8),(-9,51,4.7),(9,66,.4)]))
stripe(b.data.objects['Hock'],12,line(x-23,100*t,[(-15,43,.1),(-4,55,4.2),(11,72,.08)]))
stripe(b.data.objects['Forearm'],14,np.maximum.reduce([np.clip(1.25-abs(t-.37-.055*np.cos(2*pi*u))*18,0,1.45),line(x,t*150,[(-26,136,.1),(-8,92,5.1),(15,86,.05)]),line(x,t*150,[(-8,92,3),(8,64,.05)])]))
d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(tail),axis=0),axis=-1))]
stripe(tailobj,18,np.maximum.reduce([np.clip((q-abs(t-p))*175,0,1.23) for p,q in zip([.19,.351,.515,.686,.855],[.022,.023,.025,.024,.022])]),d/d[-1])
# Fresnel blush, satin core
nt=bone.node_tree;p=nt.nodes['Principled BSDF'];a=nt.nodes.new('ShaderNodeLayerWeight');a.location=(-650,290);r=nt.nodes.new('ShaderNodeValToRGB');r.location=(-410,290);r.color_ramp.elements[0].color=col('fff5f9');r.color_ramp.elements[1].color=col('ed56c3');nt.links.new(a.outputs[1],r.inputs[0]);nt.links.new(r.outputs[0],p.inputs[0])
pose()
if phase=='look':
 trio('Look',None)
 for n in views[3:]:render(n,Q/('Look'+n),450)
 s.view_settings.view_transform='AgX';render('Hero',Q/'AgX',480);sys.exit()
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
axis=b.data.objects.new('Mirror plane',None);G.objects.link(axis);axis.empty_display_size=.03
layer.update()
for o in list(s.objects):
 if o.type!='MESH':continue
 for m in o.modifiers:
  if m.type=='MIRROR':m.mirror_object=axis
 center=sum((V(a) for a in o.bound_box),V())/8
 pivots={'Mandible':(0,360,158),'Jaw rim':(0,360,158),'Deltoid':(71,323,56),'Thigh':(66,341,-77),'Forearm':(102,386,91),tailobj.name:(0,345,-82)}
 p=V(pt(pivots[o.name])) if o.name in pivots else center
 if o in list(W.objects):p=V(pt((0,305,50) if 'root' in o.name.lower() else (0,195,50)))
 o.data.transform(Matrix.Translation(-p),shape_keys=True);o.location=p
 if not o.data.uv_layers:o.select_set(True);layer.objects.active=o
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.uv.smart_project(island_margin=.005);b.ops.object.mode_set(mode='OBJECT');b.ops.object.select_all(action='DESELECT')
layer.update()
dg=b.context.evaluated_depsgraph_get()
def tree(o):
 ob=o.evaluated_get(dg);me=ob.data;vs=[ob.matrix_world@v.co for v in me.vertices]
 if ' pad' in o.name:print('Contact',o.name,min(v.z for v in vs))
 return BVHTree.FromPolygons(vs,[p.vertices[:] for p in me.polygons])
ts={o.name:tree(o) for o in s.objects if o.type=='MESH'}
for a in ['Saber',tailobj.name]:
 for n,tv in ts.items():
  if n!=a and ts[a].overlap(tv):print('Touch',a,n,flush=True)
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
if phase=='qa':
 trio('Review',None)

 layer.material_override=clay;render('Hero',Q/'ClayFinal',580);layer.material_override=None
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
 render('Hero',Q/'Wire',840);sys.exit()
if phase=='final':
 guide=b.data.curves.new('Caudal profile','CURVE');guide.dimensions='3D';seg=guide.splines.new('POLY');seg.points.add(len(tail)-1)
 for v,c,radius in zip(seg.points,tail,np.interp(range(49),[0,9,18,29,36,42,47,48],[21,20,18,19,18,14,4,1.3])):
  v.co=(*pt(c),1);v.radius=radius*K
 Ref.objects.link(b.data.objects.new('Tail • sweep guide',guide))
 b.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.0001));floor=b.context.object;floor.name='Studio shadow';floor.is_shadow_catcher=True;floor.hide_render=True;floor.hide_set(True)
 s.camera=cams['Hero'];s.cycles.samples=32;s.render.resolution_x=2048;s.render.resolution_y=1761;s.render.filepath='//../renders/Eclipse_Hero.png'
 for ar in b.context.screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.type='MATERIAL'
 b.ops.wm.save_as_mainfile(filepath=str(P/'Eclipse_Master.blend'))
 render('Hero',R/'Eclipse_Hero',2048,16)
 floor.hide_render=False
 for n in views:
  floor.hide_render=n=='Top';render(n,Q/('Final'+n),1000,8)
 comp('Final')
