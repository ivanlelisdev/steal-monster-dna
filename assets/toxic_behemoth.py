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
# Load-bearing sections, with broad shoulders and a tucked waist.
tube('Thorax',[(0,y,z,w,h) for y,z,w,h in [
 (-2.46,2.58,.712,.66),(-2.19,2.46,1.06,.856),(-1.71,2.39,1.394,1.112),
 (-.98,2.38,1.61,1.32),(-.22,2.39,1.49,1.15),(.64,2.43,1.41,1.09),
 (1.43,2.44,1.54,1.14),(2.11,2.39,1.39,1.01),(2.67,2.41,.84,.63),(2.81,2.44,.45,.4)]],dark,48,.129)
# Shingled breast and rump shields turn under the belly.
for end in [-1,1]:
 for k in range(3):
  y=end*(2.813-.153*k)
  z=2.31-.344*k
  w=1.42-.111*k
  tube('Chest shield' if end<0 else 'Pelvic shield',[(w*u,y-end*.538*u*u,z+.43*u*u,.311,.307-.061*abs(u))
    for u in [-1,-.8,-.56,-.29,0,.29,.56,.8,1]],plate if k==0 else '583369',32,.068,(0,1,0))
for k in range(7):
 y=-2.13+.669*k
 z=1.05+.16*abs(k-1)**.62
 w=[1.25,1.44,1.42,1.35,1.29,1.32,1.12][k]
 tube('Ventral scute',[(x*w,y+.24*abs(x),z+.648*x*x,.441-.122*abs(x),.18+.121*abs(x))
   for x in [-1,-.82,-.5,0,.5,.82,1]],'503157' if k%2 else hide,32,.058,(0,1,0))
for i,y in enumerate([-1.86,-.54,.72,1.91]):
 orb('Carapace',(0,y,2.69),(1.53,1.04,1.07-.058*i),hide,4)
 for s in [-1,1]:
  orb('Shoulder',(s*1.235,y,2.516),(.75,.69,.79),hide)
  # Each shoulder shell has its own undercut, rolled edge and stud seat.
  height=[2.727,2.47,2.37,2.32][i]
  width=[.858,.678,.641,.68][i]
  reach=[2.126,1.97,1.89,1.853][i]
  def mantle(t,x,r):
   return V((s*(x+.126*cos(t)),y+width*r*sin(t),height+.844*r*cos(t)-.18*(x-1.41)**2))
  for r0,x0,r1,x1,h in [(.642,1.02,.859,reach+.035,'394115'),(.765,.91,1,reach,lime),(.802,reach-.135,.978,reach+.049,'ACD512')]:
   vs=[];fs=[]
   for k in range(33):
    t=-1.235+2.42*k/32
    for r,x in [(r1,x0),(r1,x1),(r0,x1),(r0,x0)]:
     vs.append(mantle(t,x,r))
    if k:
     for l in range(4):
      a=k*4+l;c=k*4+(l+1)%4;fs.append((a-4,c-4,c,a))
   fs.extend([(3,2,1,0),(128,129,130,131)])
   obj('Mantle',vs,fs,h,.041)
  for t in ([-.817,.104] if i==0 else [-.43]):
   size=.177 if not i else .115
   for r,depth,factor,h in [(1,.054,1.21,'71920E'),(1.085,.071,1,'E4FA72')]:
    block('Ceramic stud',mantle(t,reach-.381,r),(size*factor,size*factor,depth),h,.04,(-t,.153*s,0))
  for k in range(2):
   tube('Flank plates',[(s*1.36,y-.37,2.37-.32*k,.365,.322),(s*1.551,y,2.217-.32*k,.324,.28),(s*1.419,y+.55,2.088-.32*k,.241,.14)],hide,32,.07)
# Horizontal lofts allow an elbow, hock and foot to share one weight line.
def loft(name,rows,h,bearing=0,exponent=.84):
 vs=[];fs=[]
 for i,(x,y,z,w,d) in enumerate(rows):
  for k in range(32):
   a=k*pi/16
   u=math.copysign(abs(cos(a))**exponent,cos(a))*w
   v=math.copysign(abs(sin(a))**exponent,sin(a))*d
   vs.append((x+u*cos(bearing)-v*sin(bearing),y+v*cos(bearing)+u*sin(bearing),z))
   if i:
    q=i*32+k;r=i*32+(k+1)%32
    fs.append((q-32,r-32,r,q))
 fs.extend([tuple(reversed(range(32))),tuple(range(len(vs)-32,len(vs)))])
 o=obj(name,vs,fs,h)
 o.modifiers.new('Contour','SUBSURF').levels=2
for s,side in [(-1,'Left'),(1,'Right')]:
 for i,y in enumerate([-1.86,-.54,.72,1.91]):
  a=[1.12,.956,.923,1.018][i]
  dy=[-1.34,-.321,.334,1.052][i]
  x=[2.78,2.614,2.54,2.58][i]
  joint(['','MidFront','MidRear','Rear'][i]+side,(s*1.42,y,2.52))
  def line(t,z):
   return V((s*(1.423+(x-1.423)*t),y+dy*t,z))
  # The forequarters sweep back at the elbow before reaching forward to the ground.
  bend=[.373,.185,-.126,-.28][i]
  def jointAt(t,z):
   return line(t,z)+V((0,bend*max(0,1-abs(z-1.72)/1.26),0))
  loft('Flexor', [(*jointAt(t,z),w*a,d*a) for t,z,w,d in [
   (1,.267,.339,.382),(1,.41,.409,.4),(.935,.623,.414,.388),(.868,.776,.376,.353),
   (.805,1.014,.441,.422),(.752,1.278,.436,.426),(.714,1.526,.377,.386),
   (.712,1.72,.455,.451),(.547,2.016,.492,.488),(.289,2.276,.564,.561),
   (.118,2.565,.515,.491),(0,2.83,.372,.35)]],hide)
  loft('Deltoid',[(*jointAt(t,z),w*a,d*a) for t,z,w,d in [
   (.682,1.626,.188,.177),(.7,1.756,.349,.334),(.672,1.916,.472,.474),
   (.566,2.122,.552,.564),(.369,2.425,.619,.61),(.199,2.66,.534,.545),
   (.078,2.912,.397,.398)]],plate)
  for z,r,h in [(1.044,.516,dark),(1.128,.553,'6D870D'),(1.389,.565,lime),(1.651,.502,'BBDD1B')]:
   length=.26 if h==lime else .079
   loft('Greave',[(*jointAt(.73+(1.62-z-dz)*.18,z+dz),a*r*f,a*r*f) for dz,f in [(-length,.919),(-length*.91,1),(0,1.026),(length*.9,.976),(length,.921)]],h,exponent=.75)
  for angle in [-.306,-1.505]:
   c=jointAt(.773,1.408)
   for offset,r,h in [(.548,.187,'678808'),(.608,.143,'E0F766')]:
    p=c+V((s*cos(angle),sin(angle),0))*offset*a
    block('Square lock',p,(.066,r*a,r*a),h,.036,(0,s*.167,angle*s))
  bearing=s*[.354,.613,.736,1.028][i]
  def foot(u,v,z):
   return (s*x+a*(u*cos(bearing)-v*sin(bearing)),y+dy+a*(u*sin(bearing)+v*cos(bearing)),z)
  loft('Foot',[(*foot(0,v,z),w*a,d*a) for z,v,w,d in [
   (0,-.052,.461,.462),(0,-.052,.493,.512),(.051,-.051,.521,.551),(.187,-.069,.534,.564),
   (.291,-.103,.537,.561),(.409,-.064,.479,.471),(.514,.016,.443,.422),(.556,.022,.402,.396)]],dark,bearing)
  loft('Ankle scales',[(*foot(0,v,z),w*a,d*a) for z,v,w,d in [
    (.431,0,.43,.395),(.491,.013,.463,.446),(.549,.011,.456,.439),(.624,.006,.412,.405)]],hide,bearing)
  for k in [-1,0,1]:
   def toe(v,z):
    return foot(k*(.314-.117*(v+.617)),v+.093*abs(k),z)
   loft('Knuckle',[(*toe(v,z),w*a,d*a) for z,v,w,d in [(.04,-.446,.161,.241),(.228,-.484,.206,.261),(.371,-.424,.194,.232),(.472,-.313,.116,.137)]],hide,bearing+k*.157)
   loft('Split hoof',[(*toe(v,z),w*a,d*a) for z,v,w,d in [
    (0,-.626,.124,.176),(0,-.626,.144,.201),(.039,-.626,.153,.221),
    (.155,-.63,.16,.219),(.266,-.597,.153,.193),(.353,-.534,.129,.147),(.393,-.46,.078,.081)]],steel,bearing+k*.159,.649)
joint('Head',(0,-2.05,2.61));head=j
# Cross sections run from the jaw joint to the nose. Both tooth rows
# share the same undulating bite line.
def sculpt(name,rows,h):
 vs=[];fs=[]
 for i,(y,w,lo,hi) in enumerate(rows):
  for k in range(48):
   t=k*pi/24
   x=math.copysign(abs(cos(t))**.68,cos(t))
   z=math.copysign(abs(sin(t))**.7,sin(t))
   vs.append((w*x,-y,lo+(hi-lo)*(.5+.5*z)))
   if i:
    q=i*48+k;r=i*48+(k+1)%48
    fs.append((q-48,r-48,r,q))
 fs.extend([tuple(reversed(range(48))),tuple(range(len(vs)-48,len(vs)))])
 o=obj(name,vs,fs,h)
 o.modifiers.new('Smooth cartilage','SUBSURF').levels=2

orb('Neck',(0,-2.25,2.68),(1.21,1.02,1.04),hide,4)
sculpt('Skull',[(2,1,2.12,3.44),(2.66,1.23,2.07,3.59),(3.19,1.126,2.24,3.47),(3.71,.857,2.27,3.04),(4,.638,2.32,2.76)],hide)
sculpt('Crown',[(2,.95,2.99,3.53),(2.55,1.09,3.01,3.724),(3,.908,2.964,3.64),(3.55,.53,2.74,3.28),(3.97,.293,2.628,2.882),(4.165,.089,2.632,2.71)],plate)
bite=[(3.04,.928,2.235,2.61),(3.57,.962,2.198,2.75),(3.925,.84,2.212,2.791),(4.21,.754,2.134,2.68),(4.394,.72,2.097,2.674),(4.62,.647,2.192,2.642),(4.81,.666,2.213,2.691),(5.033,.736,2.116,2.78),(5.212,.681,2.043,2.754),(5.385,.483,2.106,2.653),(5.455,.21,2.167,2.55),(5.463,.045,2.234,2.47)]
sculpt('Premaxilla',bite,'9CC90D')
sculpt('Palate',[(y,w*.92,z-.056,z+.102) for y,w,z,h in bite],'280F2A')
for s in [-1,1]:
 tube('Cheek ridge',[(s*.914,-2.5,2.66,.284,.538),(s*1.04,-2.99,2.56,.262,.457),(s*.974,-3.373,2.49,.223,.335),(s*.758,-3.98,2.48,.078,.179)],plate,36,.078)
 def eye(n,x,y,z,r,h):
  o=orb(n,(s*x,-y,z),r,h,4);o.rotation_euler=(.34,0,-s*.663)
 eye('Orbital hollow',.796,3.525,2.933,(.236,.487,.269),ink)
 eye('Luminous iris',.933,3.716,2.93,(.098,.217,.175),fire[1])
 eye('Slit',.994,3.769,2.926,(.038,.04,.126),ink)
 orb('Catchlight',(s*1.028,-3.79,2.98),(.027,)*3,'FFFFFF')
 tube('Supraorbital ridge',[(s*.244,-3.931,2.849,.108,.117),(s*.607,-3.83,2.939,.146,.194),(s*1.016,-3.516,3.186,.17,.224),(s*1.087,-3.167,3.296,.18,.203),(s*.896,-2.57,3.364,.192,.263)],plate,36,.064,(0,0,1))
 tube('Lower lid',[(s*.529,-3.835,2.747,.112),(s*.884,-3.709,2.709,.086),(s*1.068,-3.396,2.805,.112),(s*1.146,-3.103,2.916,.092)],hide,32,.028,(0,0,1))
 tube('Cheek flash',[(s*1.234,-3.062,2.521,.12),(s*1.187,-3.351,2.594,.103),(s*.981,-3.707,2.54,.092),(s*.782,-4.006,2.411,.043)],lime,28,.032,(0,0,1))
 rod('Hub',(s*1.233,-3.064,2.513),(s*1.314,-3.064,2.513),.119,'D6EF43')
 tube('Nasal ridge',[(s*.387,-3.72,2.702,.189,.132),(s*.426,-4.163,2.65,.091,.053),(s*.379,-4.793,2.613,.079,.077),(s*.354,-5.079,2.63,.134,.155)],'95C20C',32,.053)
 for n,r,h,extra in [('Nasal rim',(.185,.251,.14),lime,0),('Naris',(.116,.161,.052),'27320A',.099)]:
  o=orb(n,(s*(.359+extra*.42),-5.108-extra*.47,2.716+extra*.74),r,h,4)
  o.rotation_euler=(.55,-s*.41,-s*.23)
 for k in range(1,8):
  y,w,z,h=bite[k+1]
  orb('Pressure pore',(s*(w-.025),-y,z+.163),(.027,.033,.021),'658811')
 for x,y,z,r,l in [(.209,5.393,2.218,.091,.211),(.496,5.274,2.149,.098,.299),(.648,5.077,2.177,.121,.392),(.609,4.814,2.265,.076,.181),(.61,4.589,2.247,.078,.226),(.665,4.366,2.188,.127,.413),(.741,4.114,2.237,.092,.237),(.831,3.877,2.276,.09,.204),(.878,3.637,2.27,.072,.166)]:
  tooth((s*x,-y,z),(s*(x+.014),-y+.041,z-l),r,'FFF4BE')
joint('Jaw',(0,-3.07,2.245));jaw=j
sculpt('Mandible',[(y,w*.857,z-.13-.234*min(1,(5.525-y)*3),z-.067) for y,w,z,h in bite[:-1]],'85B309')
sculpt('Inner gum',[(y,w*.759,z-.16,z-.029) for y,w,z,h in bite[:-1]],'412035')
orb('Throat',(0,-3.309,2.178),(.73,.474,.267),'230E26')
orb('Tongue',(0,-4.374,2.11),(.428,.881,.138),'B3E72D')
for s in [-1,1]:
 for x,y,z,l in [(.322,5.305,1.99,.21),(.49,5.182,1.96,.193),(.554,4.94,2.04,.254),(.559,4.701,2.089,.275),(.569,4.47,2.039,.212),(.616,4.242,1.993,.224),(.691,3.99,2.042,.204),(.738,3.756,2.065,.181)]:
  tooth((s*(x-.077),-y,z),(s*(x-.059),-y+.034,z+l*.84),.069,'F1FFAA')
drops=[]
for x,z in [(.249,.469),(-.198,.212)]:
 start=V((x,-5.126,1.95))
 j=empty('Drip',start,jaw)
 drops.append(j)
 tube('Venom',[(x,-5.126,1.964,.094),(x,-5.126,1.826,.064),(x,-5.126,1.853-z,.04)],acid,24,.015)
 orb('Drop',(x,-5.126,1.853-z),(.081,.076,.126),acid)
 j.location-=jaw.location
jaw.parent=head;jaw.location-=head.location
head.rotation_euler.x=.061
head.location.y-=.18
head.location.z+=.316
for f,a in [(1,0),(16,0),(28,39),(34,35),(64,35),(78,0)]:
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
 if h not in ('9CC90D','85B309',steel,edge,dark,hide,plate,rim,lime):continue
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
view((18,-14,5.71),(0,-.613,2.782),11.15)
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
sc.render.resolution_x=1064;sc.render.resolution_y=760;sc.cycles.samples=6
sc.render.filepath='//ToxicBehemoth.png'
sc.timeline_markers.new('Idle',frame=1)
sc.timeline_markers.new('Chase',frame=16)
sc.timeline_markers.new('Settle',frame=64)
path=str(out/'ToxicBehemoth.blend')
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=path,compress=True)
b.ops.wm.open_mainfile(filepath=path)
sc=b.context.scene
root=b.data.objects['Toxic Behemoth']
jaw=b.data.objects['Jaw']
assert jaw.parent.name=='Head' and root['species']==35
for f,a in [(1,0),(34,35),(64,35),(78,0)]:
 sc.frame_set(f)
 assert abs(math.degrees(jaw.rotation_euler.x)-a)<.001
sc.frame_set(1)
dg=b.context.evaluated_depsgraph_get()
meshes=[o.evaluated_get(dg) for o in root.children_recursive if o.type=='MESH']
assert all(o.data.materials for o in meshes)
toes=[min((o.matrix_world@v.co).z for v in o.data.vertices) for o in meshes if o.name.startswith('Split hoof')]
assert len(toes)==24 and max(map(abs,toes))<.001
feet=[min((o.matrix_world@v.co).z for v in o.data.vertices) for o in meshes if o.name.startswith('Foot')]
assert len(feet)==8 and max(feet)-min(feet)<.001
pts=[o.matrix_world@v.co for o in meshes for v in o.data.vertices]
print('Bounds', [round(max(a)-min(a),2) for a in zip(*pts)],'tris',sum(len(o.data.loop_triangles) for o in meshes),flush=True)
render('ToxicRest',1)
render('ToxicChase',34)
cam=sc.camera
view((94,-63,28),(12,-11,7.83),39.2)
render('ToxicFeet',1)
view((100,69,37),(0,0,16.6),65)
render('ToxicRear',1)
view((84,-102,36.72),(0,-24.24,13.8),36.2)
render('ToxicBite',34)
render('ToxicFace',1)
