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
def pt(p):return (p[0]*K,-p[2]*K,(451-p[1])*K)
def coll(n):
 a=b.data.collections.new(n);s.collection.children.link(a);return a
G,H,W,E,A,L,C,Ref=[coll(i) for i in ['01 • Body','02 • Skull','03 • Canopy','04 • Expression','05 • Cuffs','06 • Softboxes','07 • Orthographic','08 • Guides']]
def col(h):return tuple((v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4) for v in [int(h[i:i+2],16)/255 for i in (0,2,4)])+(1,)
def mat(n,h,r=.48,glow=0,h2=None):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=col(h)
 nt=m.node_tree;p=nt.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=col(h);p.inputs['Roughness'].default_value=r;p.inputs['Specular IOR Level'].default_value=.185
 if glow:p.inputs['Emission Color'].default_value=col(h);p.inputs['Emission Strength'].default_value=glow
 if h2:
  a=nt.nodes.new('ShaderNodeTexCoord');a.location=(-930,80);z=nt.nodes.new('ShaderNodeSeparateXYZ');z.location=(-730,80);v=nt.nodes.new('ShaderNodeValToRGB');v.location=(-510,80)
  v.color_ramp.elements[0].color=col(h);v.color_ramp.elements[1].color=col(h2)
  nt.links.new(a.outputs[0],z.inputs[0]);nt.links.new(z.outputs[2],v.inputs[0]);nt.links.new(v.outputs[0],p.inputs[0])
 return m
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
def patch(n,cont,center,rings,depth,m,c=E,mirror=False,be=.29,sm=True):
 x,y=center
 rows=[]
 for scale,h in rings:
  pts=[(x+scale*(u-x),y+scale*(v-y)) for u,v in cont]
  rows.append([(a,z,depth(a,z)+h) for a,z in pts])
 return loft(n,rows,m,c,be,sm,mirror)
def oval(x,y,r,h,sl=0):return [(x+r*a,y+h*z+sl*a) for a,z in circ(28)]
phase=sys.argv[-1]
def pigment(n,a,h,r=.55):return mat(n,a,r,0,h)
fur=pigment('Cocoa','482b29','835347');dark=pigment('Palm','372020','754742');warm=pigment('Sienna','633a35','b17161');lime=pigment('Lime rind','668609','a7da1a',.39);taupe=pigment('Chest','624638','a38470')
def sq(x,e):return math.copysign(abs(x)**e,x)
def bulk(n,rows,m=fur,mir=True,e=.78,N=12,be=3,c=G):
 return loft(n,[[(x+w*sq(a,e),y,d+h*sq(z,e)) for a,z in circ(N)] for x,y,d,w,h in rows],m,c,be,False,mir)
bulk('Thorax',[(0,116,-29,40,38),(0,144,-26,91,77),(0,189,-21,124,109),(0,251,-22,110,111),(0,299,-29,90,98),(0,332,-45,56,57),(0,362,-54,22,32)],fur,False,.92,18,6)
bulk('Pelvis',[(0,219,-99,49,49),(0,266,-112,77,73),(0,314,-116,76,60),(0,349,-111,51,55),(0,370,-105,28,36)],fur,False,.9,14,6)
bulk('Haunch',[(54,262,-112,18,20),(61,283,-113,40,48),(74,317,-117,46,68),(79,339,-89,44,58),(83,347,-65,38,46),(79,367,-62,31,37),(75,393,-99,28,38),(76,410,-112,27,35),(74,431,-122,32,31)],fur,be=5)
bulk('Heel',[(74,402,-124,21,24),(74,414,-110,32,42),(74,433,-106,34,45),(74,450.5,-110,33,41)],dark,e=.48,be=4)
bulk('Deltoid',[(96,158,-19,30,43),(110,179,-24,52,66),(126,217,-29,57,67),(144,267,-27,60,68),(153,300,18,59,64),(160,341,48,54,53)],fur,be=6)
bulk('Triceps',[(148,228,-19,26,43),(163,245,-21,43,62),(165,277,-10,44,62),(162,320,18,40,47)],warm,be=4)
bulk('Grip',[(157,304,29,43,45),(162,338,54,62,58),(165,375,61,60,48),(166,409,62,53,39),(166,421,84,48,47),(161,443,91,39,24)],dark,e=.57)
for j in range(3):
 x=122+40*j;d=107-7*j
 bulk('Knuckle '+str(j+1),[(x-1,337,d-27,16,32),(x+3,360,d-10,22,44),(x+13,397,d+14,21,44),(x+10,415,d+21,21,43),(x-9,438,d+16,20,35),(x-16,451,d+4,16,22)],pigment('Walnut '+str(j),'412628','79534e'),e=.34,N=8,be=3.5)
bulk('Thumb',[(127,332,74,16,28),(106,362,107,22,32),(93,390,148,18,25),(99,414,151,14,17)],dark,e=.6,be=5)
bulk('Cranium',[(0,102,83,39,39),(0,127,89,63,58),(0,170,93,76,71),(0,221,91,72,72),(0,258,98,56,57),(0,282,109,34,39)],fur,False,.74,14,4,H)
bulk('Crest',[(0,84,99,3,6),(0,98,111,22,29),(0,126,131,22,36),(0,141,144,19,27),(0,152,154,6,11)],warm,False,.55,8,2,H)
bulk('Jaw',[(0,178,130,35,29),(0,203,140,48,43),(0,233,138,51,35),(0,257,133,47,30),(0,282,139,30,14)],taupe,False,.55,12,4,H)
def cuff(a,y,r):
 u=cos(a);v=sin(a)
 return V((169+r*u+.16*y,326+y+.29*r*u-.43*r*v,51+.7*y+r*v))
N=14
rows=[[cuff(i*2*pi/N,y,r) for i in range(N)] for y,r in [(-37,44),(-41,70),(-34,78),(36,80),(44,74),(44,47)]]
vs=sum(rows,[]);fs=[]
for j in range(len(rows)):
 for i in range(N):
  a=j*N+i;t=j*N+(i+1)%N;fs.append((a,t,(t+N)%len(vs),(a+N)%len(vs)))
geom('Bracer',vs,fs,lime,A,2.5,False,True)
views=['Hero','Front','Side','RearQuarter','Back','Top']
boxes=[(49,76,515,453),(530,81,1025,453),(1076,74,1486,453),(46,530,513,909),(534,530,1017,909),(1033,533,1490,906)]
sheet=Image.open(D.parents[1]/'concepts/MossKong-Turnaround.png');cams={}
for n,box,angle,w in zip(views,boxes,[-34,0,-90,145,180,0],[560,542,470,572,548,546]):
 im=sheet.crop(box);file=Q/(n+'Guide.png');im.save(file)
 o=b.data.objects.new(n+' Guide',None);Ref.objects.link(o);o.empty_display_type='IMAGE';o.data=b.data.images.load(str(file));o.data.pack();o.empty_display_size=im.width*K
 cam=b.data.objects.new(n,b.data.cameras.new(n));C.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=w*K;cams[n]=cam
 target=V(pt((28,273,16) if n=="Hero" else (0,266,3)))
 direction=V((sin(math.radians(angle)),-cos(math.radians(angle)),.043 if n!='Side' else .022)) if n!='Top' else V((0,.0001,1))
 cam.location=target+direction*6;cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
 if n=='Hero':cam.data.type='PERSP';cam.data.lens=36*6/(w*K)
 if n=='Top':cam.rotation_euler.rotate_axis('Z',pi)
 o.rotation_euler=cam.rotation_euler;o.location=target-direction*.82
s.world=b.data.worlds.new('Sky');s.world.color=(.24,.235,.24)
for n,pos,power,size,h in [('Key',(-1.15,-1.65,1.95),55,1.54,'fff2ec'),('Fill',(1.25,-1.4,.82),18,1.2,'f7ecff'),('Rim',(0,.9,1.72),19,1.2,'fff5ee')]:
 o=b.data.objects.new(n,b.data.lights.new(n,'AREA'));L.objects.link(o);o.location=pos;o.rotation_euler=(V(pt((0,280,0)))-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.size=size;o.data.color=col(h)[:3]
s.render.engine='CYCLES';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.max_bounces=4
pr=b.context.preferences.addons['cycles'].preferences;pr.compute_device_type='CUDA';pr.get_devices()
for dev in pr.devices:dev.use=dev.type=='CUDA'
s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE'
s.render.film_transparent=True;s.view_settings.view_transform='Standard';s.render.image_settings.color_mode='RGBA'
s.render.use_persistent_data=True
def render(n,key,w=560,samples=4):
 s.camera=cams[n];s.render.resolution_x=w;s.render.resolution_y=round(w*(1 if n=='Side' else 1 if n in ['Front','Back','Top'] else .83));s.render.resolution_percentage=100;s.cycles.samples=samples
 s.render.filepath=str(key)+'.png';b.ops.render.render(write_still=True)
def white(file):
 im=Image.open(file).convert('RGBA');bg=Image.new('RGB',im.size,'white');bg.paste(im,(0,0),im);return bg
clay=mat('Porcelain','a59ca9');black=mat('Silhouette','000000');black.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0
layer=b.context.view_layer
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
 for n in ['Hero','Front','Side']:render(n,Q/(name+n),410,2)
 comp(name)
Ref.hide_render=True;Ref.hide_viewport=True
if phase=='block':trio('Block',black);sys.exit()
cream=pigment('Sandstone','aa8170','f3ddd0',.44);brow=pigment('Cashew','b48b76','e6cabb');ink=mat('Espresso','1b0c08',.3);ivory=mat('Ivory','fff2d6',.35);amber=pigment('Amber','ff960c','763309',.21);tongue=pigment('Papaya','c73132','ff7873',.35)
def plaque(n,p,ct,depth,m,h=5,mir=True,be=1.5,c=H):
 return patch(n,p,ct,[(.83,-13),(1,0),(.91,h*.7),(.47,h),(.13,h*1.05)],depth,m,c,mir,be,False)
def face(x,y):return 173-.48*abs(x)
for n,r,h,m in [('Socket',21,19,ink),('Sclera',17.5,15,ivory),('Iris',14.6,14,amber),('Pupil',10,11,ink),('Glint',4,4,mat('Reflection','ffffff',.13))]:
 j=['Socket','Sclera','Iris','Pupil','Glint'].index(n);x=[30,30,28,26,32][j];y=[182,181,181,180,176][j]
 plaque(n,oval(x,y,r,h,-2),(x,y),lambda a,b:face(a,b)+[1,4,7,10,14][j],m,4,True,.45,E)
half=[(0,161),(24,148),(50,139),(63,151),(61,163),(50,160),(27,173),(10,182),(0,183)]
plaque('Brow',half+ [(-x,y) for x,y in half[-2:0:-1]],(0,170),lambda x,y:181-.5*abs(x),brow,10,False,2)
plaque('Brow crease',[(-1,163),(1,163),(.5,182),(-.5,182)],(0,170),lambda x,y:190,fur,1,False,.15)
plaque('Temple',[(16,113),(43,108),(63,128),(66,150),(39,138),(20,145)],(41,127),lambda x,y:159-.49*x,fur,4)
def ring(n,rows,m,c,mir=False,be=1,closed=True):
 k=len(rows[0]);fs=[]
 for j in range(len(rows)):
  for i in range(k if closed else k-1):
   a=j*k+i;t=j*k+(i+1)%k;fs.append((a,t,(t+k)%(len(rows)*k),(a+k)%(len(rows)*k)))
 if not closed:
  for i in [0,k-1]:fs.append([i+j*k for j in range(len(rows))])
 return geom(n,sum(rows,[]),fs,m,c,be,True,mir)
def ear(x,y):return 117+.65*(x-81)
ring('Ear helix',[[(80+r*x,184+r*1.25*y,ear(80+r*x,184)+d) for x,y in circ(20)] for r,d in [(6,-18),(17,-12),(20,0),(18,7),(13,9),(10,3),(8,-9)]],brow,H,True)
plaque('Concha',oval(80,185,13,16),(80,185),lambda x,y:ear(x,y)-10,dark,2)
outer=[(-51,236),(-46,211),(-32,199),(-18,188),(0,185),(18,188),(32,199),(46,211),(51,236),(47,258),(31,283),(0,289),(-31,283),(-47,258)]
inner=[(-34,236),(-30,220),(-23,215),(-13,215),(0,216),(13,215),(23,215),(30,220),(34,236),(29,256),(21,263),(0,264),(-21,263),(-29,256)]
rows=[]
for t,h in [(0,-42),(0,-5),(.18,1),(.87,3),(1,0),(1,-21)]:
 row=[]
 for (a,z),(u,w) in zip(outer,inner):
  x=a+(u-a)*t;y=z+(w-z)*t
  row.append((x,y,205-.38*abs(x)-.43*(y-215)+h))
 rows.append(row)
ring('Muzzle rim',rows,cream,H,be=1.8)

plaque('Palate',outer,(0,236),lambda x,y:192-.3*abs(x)-.43*(y-215),pigment('Garnet','721f20','230409'),2,False,1,E)
plaque('Tongue',oval(0,252,18,11),(0,253),lambda x,y:182-.23*abs(x),tongue,6,False,1,E)
plaque('Nares',oval(10,198,6,2.9,-3.5),(10,198),lambda x,y:213-.39*x,ink,1.5,True,.4)
bulk('Upper canine',[(22,211,197,7,6),(22,217,197,6,5),(21,228,195,1,1)],ivory,True,.68,10,.8,E)
bulk('Lower canine',[(20,250,182,1,1),(21,260,180,6,5),(21,266,179,6,5)],ivory,True,.74,10,.8,E)
for y,d in [(216,202),(261,184)]:bulk('Incisor',[(7,y-4,d,6,3),(7,y+3,d,6,3)],ivory,True,.45,8,1,E)
plaque('Pectoral',[(1,269),(83,251),(73,300),(39,319),(1,319)],(41,291),lambda x,y:98-.46*x-.44*(y-265),taupe,8,True,3,G)
bulk('Belly band',[(0,292,29,70,37),(0,317,29,65,32),(0,335,24,48,27)],taupe,False,.78,14,3)
for j in range(3):
 bulk('Toe',[(52+22*j,425,-69,9,13),(52+22*j,433,-62,11,20),(52+22*j,451,-62,11,23)],dark,e=.45,N=8,be=2)
if phase=='face':trio('Face',None);sys.exit()
leaf=pigment('Basil','597d06','a8da23');bud=pigment('Spring','78a008','c5e844');pad=pigment('Chartreuse','93bb11','d5ef66',.4);olive=mat('Underleaf','466307')
def blade(start,end,w,m,mir=True,mark=False):
 a=V(start);d=V(end)-a
 out=V((.7,-1,1.2)) if end[2]>30 else V((.37 if mir else 0,-1,-.72))
 side=d.cross(out).normalized();up=side.cross(d).normalized()
 def at(t):return a+d*t+up*(sin(t*pi)*13)
 rows=[]
 for t,r in [(0,.27),(.23,.77),(.48,1),(.74,.65),(.96,.14),(1,.04)]:
  rows.append([at(t)+side*(u*w*r)+up*h*sqrt(r) for u,h in [(0,16),(.91,6),(1,1),(.91,-7),(0,-11),(-.91,-7),(-1,1),(-.91,6)]])
 ob=loft('Mantle',rows,m,W,2,False,mir);ob.data.materials.append(olive)
 for f in ob.data.polygons:
  if (f.index-2)%8 in (3,4) and f.index>=2:f.material_index=1
 if mark:tile('Leaf diamond',at(.49)+up*14,side,d.normalized(),up,11,mir)
def tile(n,a,u,v,normal,r,mir=True):
 rows=[]
 for z,k in [(-8,.98),(3,1),(7,.86)]:
  rows.append([a+normal*z+(x*u+y*v)*k*r for x,y in [(1,.84),(.84,1),(-.84,1),(-1,.84),(-1,-.84),(-.84,-1),(.84,-1),(1,-.84)]])
 loft(n,rows,pad,A,1.4,False,mir)
for ang,z,r in [(1.27,6,16),(1.92,-12,16),(.26,-9,11),(-.94,7,13),(-1.92,-6,13),(-2.88,8,11)]:
 normal=(cuff(ang+.01,z,79)-cuff(ang-.01,z,79)).cross(cuff(ang,1,79)-cuff(ang,0,79)).normalized()
 if normal.dot(V((cos(ang),0,sin(ang))))<0:normal=-normal
 v=V((.16,1,.7)).normalized();u=v.cross(normal).normalized()
 tile('Cuff tile',cuff(ang,z,78),u,v,normal,r)
blade((0,115,-49),(0,232,-178),55,leaf,False,True)
blade((25,147,-18),(104,191,-156),41,leaf,True,True)
blade((38,132,0),(161,180,-55),41,bud)
blade((49,137,27),(151,199,86),46,leaf,True,True)
blade((54,151,51),(105,229,93),31,leaf)
blade((33,135,32),(118,113,-23),38,bud)
blade((14,145,9),(97,107,-95),34,leaf)
blade((14,144,41),(63,90,-29),33,bud)
blade((0,117,10),(0,158,-137),43,bud,False,True)
bulk('Elbow wedge',[(192,254,-25,5,7),(195,263,-20,19,26),(196,285,-10,20,23),(191,303,0,9,15)],fur,True,.55,7,2)
blade((82,157,13),(166,184,30),29,leaf)
blade((53,142,-5),(129,152,58),32,bud,True,True)
if phase=='clay':trio('Clay',clay);sys.exit()
if phase=='look':
 trio('Look',None)
 for n in views[3:]:render(n,Q/('Look'+n),360,3)
 s.view_settings.view_transform='AgX';render('Hero',Q/'AgX',410,3);sys.exit()
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
axis=b.data.objects.new('Sagittal mirror',None);G.objects.link(axis);axis.empty_display_size=.03;axis['Species']=2
layer.update()
for o in list(s.objects):
 if o.type!='MESH':continue
 for mod in o.modifiers:
  if mod.type=='MIRROR':mod.mirror_object=axis
 center=sum((V(a) for a in o.bound_box),V())/8
 pivots={'Jaw':(0,195,109),'Muzzle rim':(0,195,109),'Cranium':(0,194,62),'Deltoid':(109,214,-18),'Haunch':(59,302,-119),'Bracer':(160,326,51),'Grip':(160,326,51),'Thorax':(0,258,0)}
 p=V(pt(pivots[o.name])) if o.name in pivots else center
 o.data.transform(Matrix.Translation(-p));o.location=p
 o.select_set(True);layer.objects.active=o
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.uv.smart_project(island_margin=.004);b.ops.object.mode_set(mode='OBJECT');b.ops.object.select_all(action='DESELECT')
layer.update()
dg=b.context.evaluated_depsgraph_get()
trees={}
for o in s.objects:
 if o.type!='MESH':continue
 ob=o.evaluated_get(dg);me=ob.data;vs=[ob.matrix_world@v.co for v in me.vertices]
 trees[o.name]=BVHTree.FromPolygons(vs,[p.vertices[:] for p in me.polygons])
 if o.name.startswith(('Knuckle','Heel','Toe')):print('Contact',o.name,min(p.z for p in vs),flush=True)
for name,t in trees.items():
 if not any(t.overlap(v) for n,v in trees.items() if name!=n):print('Isolated',name,flush=True)
 if name.startswith(('Upper canine','Lower canine','Thumb','Bracer')):print(name,[k for k,v in trees.items() if k!=name and t.overlap(v)],flush=True)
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
 cam=cams['Top'];cam.location.z=-4;cam.rotation_euler=(0,pi,0);render('Top',Q/'Soles',430)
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
 s.render.threads_mode='FIXED';s.render.threads=6
 b.ops.mesh.primitive_plane_add(size=70,location=(0,0,-.0002))
 floor=b.context.object;floor.name='Contact shadows';floor.is_shadow_catcher=True;floor.hide_render=True;floor.hide_set(True)
 s.camera=cams['Hero'];s.cycles.samples=32;s.render.resolution_x=2048;s.render.resolution_y=1700;s.render.filepath='//../renders/MossKong_Hero.png'
 for ar in b.context.screen.areas:
  if ar.type=='VIEW_3D':
   sp=ar.spaces.active;sp.region_3d.view_perspective='CAMERA';sp.overlay.show_overlays=False;sp.shading.type='MATERIAL'
 b.ops.wm.save_as_mainfile(filepath=str(P/'MossKong_Master.blend'))
 s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE'
 render('Hero',R/'MossKong_Hero',2048,16)
 for n in views:
  floor.hide_render=n=='Top'
  render(n,Q/('Final'+n),960,8)
 comp('Final')
