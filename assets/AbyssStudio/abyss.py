import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.69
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

vio=paint('Imperial violet','6544B7',.48)
back=paint('Ultraviolet','9168E3',.47)
dark=paint('Plum','342764',.57)
lime=paint('Citron','BDFA51',.42,.09)
acid=paint('Venom','A4F500',.21,.34)
ink=paint('Eclipse','1A0C26',.41)
eye=paint('Sulphur','C4FF19',.29,.28)
white=paint('Glint','FFFFFF',.15,1)
tooth=paint('Ivory','FFF1D2',.37)
gum=paint('Gums','8E2442',.49)
throat=paint('Abyss','390E20',.58)
pink=paint('Coral','F35969',.41)
lilac=paint('Amethyst','D791F5',.34)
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
root=bone('Root',(0,0,0),(0,0,1))
sp=bone('Spine',(-2.81,0,2.19),(-.32,0,2.964),root)
neck=bone("Neck",(-.32,0,2.964),(.65,0,3.27),sp)
head=bone('Head',(.65,0,3.27),(3,0,3.74),neck)
jaw=bone('Jaw',(1.31,0,3.25),(3,0,3.58),head)
def bands(o,*materials):
 for m in materials:o.data.materials.append(m)
 for p in o.data.polygons:
  x,y,z=p.center/S;p.material_index=shade(x,abs(y),z)
def shade(x,y,z):return int(z<2.09+.09*x)
indigo=paint('Midnight','40337F',.58)
aqua=paint('Lagoon','15C1D2',.36,.13)
talon=paint('Blue steel','2466A2',.42)
jade=paint('Tidal green','2CD99A',.41,.32)
tail=bone('Tail.1',(-2.81,0,2.19),(-4.64,0,2.07),sp)
tip=bone('Tail.2',(-4.64,0,2.07),(-5.714,0,3.31),tail)
fork=bone('Fluke',(-5.714,0,3.31),(-4.842,0,5.01),tip)
body=[(-3.97,2.06,.536,.512),(-3.52,2.134,.74,.731),(-3.02,2.204,.875,.83),(-2.61,2.263,.887,.846),(-2.08,2.348,.845,.861),(-1.51,2.478,.852,.932),(-.84,2.7,.979,1.039),(-.324,2.865,1.102,1.151),(.21,3.052,1.123,1.199),(.72,3.25,1.081,1.217),(1.1,3.29,1.1,1.26),(1.38,3.33,1.07,1.2),(1.54,3.37,.96,1.03),(1.691,3.42,.73,.81)]
weights=[tail,blend(tail,sp,.47),sp,sp,sp,sp,blend(sp,neck,.11),blend(sp,neck,.44),blend(neck,head,.18),blend(neck,head,.78)]+[head]*4
hull=profile('Mantle',indigo,weights,[(x,0,z,w,h) for x,z,w,h in body],shape=ring(24,.94),be=.026)
bands(hull,lime)
# Keep the countershading seam on a continuous longitudinal edge.
for p in hull.data.polygons:
 if p.index>1:p.material_index=int(13<=(p.index-2)%24<=20)
def line(x):return 3.25+.215*(x-1.31)
def shell(name,seq,sign,mat,key):
 shapes=[]
 for x,w,h in seq:
  a=[(1,.12),(.99,.28),(.91,.52),(.75,.75),(.51,.91),(.26,.98),(0,1)]
  section=a+[(-u,v) for u,v in a[-2::-1]]+[(-.95,.023),(-.81,0),(-.52,.07),(0,.12),(.52,.07),(.81,0),(.95,.023)]
  shapes.append([(x,w*u,line(x)+sign*(h*v+.001)) for u,v in section])
 return loft(name,shapes,mat,[key]*len(seq),.029)
upper=[(.77,1.04,1.29),(1.22,1.11,1.33),(1.66,1.106,1.23),(2,1.05,1.1),(2.35,.96,.95),(2.68,.84,.77),(2.98,.675,.61),(3.24,.455,.46),(3.4,.23,.32),(3.455,.051,.21)]
def shade(x,y,z):return int(z<line(x)+min(.48,.12+.32*(x-1.15)))
snout=shell('Rostrum',upper,1,vio,head)
bands(snout,lime)
for p in snout.data.polygons:
 if p.index>1:p.material_index=int((p.index-2)%20 not in range(2,10))
for v in snout.data.vertices:
 i,j=divmod(v.index,20)
 if j in (2,10):v.co.z=(line(upper[i][0])+[.15,.21,.268,.284,.356,.38,.328,.29,.235,.16][i])*S
lower=[(1.18,1.04,1.1),(1.5,1.06,1.035),(1.85,1,.87),(2.24,.9,.69),(2.62,.76,.51),(2.91,.57,.4),(3.14,.36,.32),(3.23,.095,.255)]
shell('Mandible',lower,-1,lime,jaw)
for sign,seq,key in [(1,upper,head),(-1,lower,jaw)]:
 def pad(n,m,dy,k):
  profile(n,m,key,[(x,0,line(x)+sign*dy,w*k,.068 if k>.8 else .052) for x,w,h in seq[1:-1]],shape=ring(16,.69),be=.014)
 pad('Gingiva',gum,.062,.924)
 pad('Oral velvet',throat,.024,.845)
 for side in [-1,1]:
  for i,(x,w) in enumerate(([(1.95,.957),(2.39,.869),(2.79,.721),(3.101,.512),(3.286,.16)] if sign==1 else [(1.88,.778),(2.24,.71),(2.59,.593),(2.86,.405),(3,.14)])):
   h=[.28,.376,.367,.321,.235][i]*(1 if sign==1 else .72)
   profile('Serration',tooth,key,[(x-.074*t,side*(w+(.045 if sign==1 else -.04)*t),line(x)+sign*(.072-h*t),a*(.16 if i<3 else .105),a*(.083 if i<3 else .114)) for t,a in [(0,.91),(.23,1),(.71,.52),(1,.055)]],True,ring(7),.012)
profile('Tongue',pink,jaw,[(x,0,line(x)+d,w,h) for x,w,d,h in [(1.61,.31,-.06,.065),(1.93,.52,.005,.115),(2.36,.51,.019,.105),(2.69,.38,.03,.079),(2.82,.166,.03,.027)]],be=.018)
profile('Pharynx',throat,[jaw,blend(jaw,head,.22),blend(jaw,head,.51),blend(jaw,head,.83),head],[(1.75,0,z+.79,.34,w) for z,w in [(2.21,.64),(2.32,.78),(2.48,.84),(2.62,.79),(2.76,.71)]],True,be=.022)
drip=bone('Venom',(3,0,3.22),(3,0,2.57),jaw)
profile('Suspended toxin',acid,drip,[(3.029,-.103,z+.79,r,r) for z,r in [(1.596,.025),(1.66,.093),(1.755,.1),(2.03,.061),(2.23,.046),(2.41,.109),(2.61,.19)]],True,ring(14,1),.022)
for side in [-1,1]:
 suffix='.L' if side>0 else '.R'
 def pane(n,m,key,x,y,z,w,h,depth,tilt=0,slope=0,shape=ring(12,.9)):
  rows=[]
  for r,d in [(1,0),(.99,.45),(.83,.84),(.55,1),(.2,1.03)]:
   rows.append([(x+w*u*r,side*(y+d*depth+slope*w*u*r),z+.79+(h*v+tilt*w*u)*r) for u,v in shape])
  return loft(n+suffix,rows,m,[key]*5,.012)
 socket=[(-1,.65),(-.79,-.36),(-.48,-.85),(-.05,-1),(.47,-.81),(.82,-.29),(1,.44),(.52,.56),(-.39,.72)]
 pane('Orbit',ink,head,2.02,.904,3.155,.445,.326,.129,-.26,-.21,socket)
 for n,m,x,y,z,w,h,d in [('Iris',eye,2.059,1.009,3.123,.243,.204,.045),('Pupil',ink,2.126,1.009,3.164,.142,.144,.068),('Catchlight',white,2.052,1.05,3.217,.069,.069,.049)]:
  pane(n,m,head,x,y,z,w,h,d,0,-.21,ring(20,1))
 pane('Supraorbital ridge',back,head,2.015,.824,3.392,.722,.144,.252,-.31,-.19,[(-1,-.38),(.88,-.61),(1,.08),(.58,.91),(-.37,.78)])
 pane('Naris',dark,head,2.92,.531,3.252,.101,.041,.148,-.58,-.42)
 for i in range(3):
  x=.88-i*.24
  pane('Gill',dark,head,x,1.048+i*.007,2.641-i*.09,.085,.445-.051*i,.045,.04,.16,[(-.77,-.29),(.75,-1),(.09,-.21),(.25,.46),(1,1),(-.61,.43)])
 pane('Temple',vio,head,1.312,.948,2.748,.439,.482,.182,-.31,.045,ring(9,.73))
 pane('Crown ridge',back,head,2.387,.219,3.619,.641,.084,.221,-.36,-.075)
coil=[(-3.11,0,2.151,.642),(-3.967,0,2.06,.567),(-4.628,0,2.063,.499),(-5.251,0,2.273,.458),(-5.644,0,2.724,.417),(-5.733,0,3.317,.357),(-5.652,0,3.75,.316),(-5.526,0,4.065,.266),(-5.308,0,4.49,.233),(-5.058,0,4.784,.181),(-4.81,0,4.982,.157),(-4.426,0,5.169,.021)]
o=path('Riptide',indigo,[sp,tail,blend(tail,tip,.44),tip,tip,blend(tip,fork,.65)]+[fork]*6,coil,.046,12)
o.data.materials.append(lime)
for p in o.data.polygons:
 if 1<p.index<74 and (p.index-2)%12 in (9,10,11,0,1,2):p.material_index=1
for i in [3,5,7]:
 a,bp,c=[V(v[:3]) for v in coil[i-1:i+2]];axis=(c-a).normalized()
 path('Tide band',vio,tip if i==3 else fork,[(*(bp+axis*r),coil[i][3]*k) for r,k in [(-.201,1.04),(-.146,1.139),(.108,1.124),(.147,.971)]],.029)
# Crescent outline follows the side-view landmarks. Sweep from heel to tip.
def arc(a,b,c,t):
 return V(a)*(1-t)**2+V(b)*2*t*(1-t)+V(c)*t*t
creamline=paint("Lemon","E6FF70",.37,.15)
def crest(name,key,outer,inner,cap,scale,offset=0,mark=True):
 def surface(u,v,sign):
  x,z=arc(*outer,u).lerp(arc(*inner,u),v)
  width=scale*(.012+(1-u)**.67*(.049+.102*sin(pi*v)+.108*max(0,1-v*4)))
  return (x,sign*(width+offset),z)
 def build():
  rows=[]
  for i in range(25):
   u=i/24
   rows.append([surface(u,j/16,d) for d in (1,-1) for j in (range(17) if d==1 else range(16,-1,-1))])
  blade=loft(name,rows,jade,[key]*25,.007)
  blade.data.materials.append(cap)
  heat=blade.data.attributes.new(name='Depth',type='FLOAT',domain='POINT')
  for v in blade.data.vertices:
   i,j=divmod(v.index,34);v0=min(j,33-j)/16
   heat.data[v.index].value=min(1,.02+max(0,v0-.24)*1.25+.28*(i/24)**2)
  for p in blade.data.polygons:
   j=(p.index-2)%34
   if j in (33,0,1,2,3,29,30,31,32):p.material_index=1
   p.use_smooth=j not in (33,3,29)
 build()
 for side in (-1,1):
  def stroke(label,mat,points,r):
   seq=[]
   for i in range(13):
    t=i/12;u,v=arc(*points,t)
    x,y,z=surface(u,v,side)
    seq.append((x,y,z,scale*(.004+r*sin(pi*t)**.75)))
   path(name+label,mat,key,seq,.002,7)
  stroke(' glint',back if cap==vio else creamline if cap==lime else aqua,[(.035,.058),(.59,.035),(.964,.078)],.018)
  if mark:
   stroke(' streak',lime,[(.235,.503),(.538,.63),(.96,.811)],.024)
   stroke(' fleck',lime,[(.163,.372),(.293,.461),(.277,.496)],.068)
   stroke(' spark',lime,[(.389,.386),(.434,.535),(.526,.606)],.022)
crest('Crown',neck,[(1.23,3.927),(-.137,6.125),(-2.713,6.016)],[(-1.583,3.372),(-1.258,5.321),(-2.725,5.988)],vio,1)
crest('Crown spur',neck,[(-.536,3.578),(-.72,4.616),(-1.94,4.927)],[(-1.994,3.144),(-1.36,4.211),(-1.952,4.897)],lime,.65,.081,False)
crest('Breaker',sp,[(-1.282,3.267),(-1.902,4.398),(-3.318,4.33)],[(-3.035,2.832),(-2.714,3.983),(-3.325,4.309)],talon,.72)
crest('Breaker spur',sp,[(-2.291,2.99),(-2.639,3.586),(-3.441,3.65)],[(-3.485,2.63),(-3.051,3.35),(-3.452,3.628)],lime,.48,.053,False)
crest('Wake',sp,[(-3.131,2.608),(-3.514,3.138),(-4.293,3.039)],[(-4.04,2.356),(-3.902,2.897),(-4.304,3.021)],talon,.48,0,False)
def fluke(u,v,side):
 top=arc((-6.36,4.245),(-5.255,6.206),(-2.49,6.704),u)
 if u<=.26:bottom=arc((-6.36,4.205),(-5.953,4.46),(-5.778,4.01),u/.26)
 elif u<=.72:bottom=arc((-5.778,4.01),(-4.59,5.04),(-3.664,4.337),(u-.26)/.46)
 elif u<=.84:bottom=arc((-3.664,4.337),(-3.893,4.97),(-3.774,5.393),(u-.72)/.12)
 else:bottom=arc((-3.774,5.393),(-3.442,6.227),(-2.51,6.679),(u-.84)/.16)
 x,z=top.lerp(bottom,v)
 depth=.008+(.042+.08*sin(pi*v))*(sin(pi*u)**.68)
 return V((x,side*depth,z))
us=[i/50 for i in range(51)]
rows=[[fluke(u,j/10,k) for k in (1,-1) for j in (range(11) if k==1 else range(10,-1,-1))] for u in us]
blade=loft('Moon fluke',rows,jade,[fork]*len(rows),0)
heat=blade.data.attributes.new(name='Depth',type='FLOAT',domain='POINT')
for v in blade.data.vertices:
 i,j=divmod(v.index,22)
 heat.data[v.index].value=.013+.708*us[i]+.201*min(j,21-j)/10
for poly in blade.data.polygons:poly.use_smooth=True
path('Turquoise keel',aqua,fork,[(*fluke(u,0,0),.012+.101*sin(pi*u)**.65) for u in us],.003)
for side in (-1,1):
 for j,(start,mid,end) in enumerate([
  ((-6.12,.048,4.544),(-4.85,.112,6.235),(-2.66,.026,6.64)),
  ((-4.593,.107,5.06),(-4.177,.145,5.322),(-3.782,.074,5.397)),
  ((-4.611,.115,5.066),(-4.012,.114,5.055),(-3.701,.045,4.44))]):
  pts=[]
  for i in range(24):
   t=i/23;x,y,z=arc(start,mid,end,t)
   pts.append((x,y*side,z,.009+(.043 if j==0 else .023)*sin(pi*t)))
  path('Fluke ray',aqua if j==0 else lime,fork,pts,.002,8)
nt=jade.node_tree
attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Depth'
grad=nt.nodes.new('ShaderNodeValToRGB');ramp=grad.color_ramp
ramp.elements[0].color=(.002,.157,.236,1);ramp.elements[1].color=(.64,1,.013,1)
ramp.elements.new(.37).color=(.003,.661,.357,1)
ramp.elements.new(.8).color=(.309,.922,.017,1)
nt.links.new(attr.outputs['Fac'],grad.inputs[0])
for slot in ['Base Color','Emission Color']:nt.links.new(grad.outputs[0],nt.nodes['Principled BSDF'].inputs[slot])
for x,z,w,k,sign in [(-4.89,1.826,.422,tip,-1),(-2.336,1.63,.493,sp,-1),(-1.427,1.84,.442,sp,-1)]:
 profile('Finlet',lime,k,[(x-w*t,0,z+w*sign*h,w*r,.147*r) for t,h,r in [(0,0,1),(.21,.73,.612),(1.24,1.134,.051)]],True)
legs=[]
for side in (-1,1):
 suffix='.L' if side>0 else '.R'
 for fore in [True,False]:
  n=('Fore' if fore else 'Hind')+suffix
  a,c,d,e=[V((x,y*side,z)) for x,y,z in ([(.035,.809,2.921),(-.891,1.31,1.974),(.587,1.756,.492),(1.067,1.835,.183)] if fore else [(-2.856,.584,2.325),(-3.766,1.029,1.159),(-4.586,1.291,.416),(-3.962,1.319,.171)])]
  upper=bone('Upper'+n,a,c,sp);shin=bone('Lower'+n,c,d,upper);foot=bone('Foot'+n,d,e,shin)
  legs.append((upper,shin,foot,a,c,d,fore,side))
  path('Brachium' if fore else 'Haunch',vio if fore else indigo,upper,[(*a.lerp(c,t),w) for t,w in ([(-.21,.241),(.049,.519),(.39,.555),(.836,.39),(1.096,.28)] if fore else [(-.287,.284),(.029,.64),(.403,.639),(.811,.472),(1.098,.291)])])
  path('Carpus',vio if fore else indigo,[upper,blend(upper,shin,.72),shin,shin,shin],[(*c.lerp(d,t),w) for t,w in [(-.109,.245),(.054,.389),(.55,.307),(.841,.239),(1.139,.271)]])
  if fore:
   path('Reef pauldron',vio,upper,[(*a.lerp(c,t),w) for t,w in [(-.27,.514),(-.12,.697),(.19,.762),(.369,.794)]])
   pane('Bezel',back,upper,-.184,1.431,2.147,.354,.224,.298,.147,-.241,ring(8,.52))
   pane('Inlay',lime,upper,-.188,1.569,2.147,.262,.158,.23,.147,-.241,ring(8,.48))
   spur=profile('Spur',jade,shin,[(x,y*side,z,w,h) for x,y,z,w,h in [(.364,1.833,.39,.269,.172),(.004,1.922,.715,.48,.17),(-.571,1.92,1.189,.57,.155),(-1.036,1.818,1.629,.453,.113),(-1.718,1.71,2.121,.036,.028)]],True)
   heat=spur.data.attributes.new(name='Depth',type='FLOAT',domain='POINT')
   for v in spur.data.vertices:heat.data[v.index].value=[.45,.94,.74,.43,.29][v.index//12]
   path('Spur crest',back,shin,[(-1.724,1.71*side,2.117,.027),(-.675,1.74*side,1.831,.176),(.462,1.76*side,.444,.179)])
  else:
   pane('Thigh blade',vio,upper,-3.272,1.211,.99,.617,.307,.238,.86,.04,ring(10,.86))
  x,y=d.x,d.y
  profile('Palm',indigo,foot,[(x+.08,y,.024,.367,.431),(x+.188,y,.189,.503,.48),(x+.081,y,.419,.391,.391),(x,y,.537,.186,.197)],True)
  for j in [-1,0,1]:
   profile('Cerulean talon',aqua if j==side and fore else talon,foot,[(x+u-.111*j*j,y+j*w,z,r,h) for u,w,z,r,h in [(.528,.372,0,.349,.161),(.515,.359,.066,.384,.181),(.393,.312,.248,.337,.184),(.218,.272,.386,.241,.151),(.117,.22,.458,.107,.082)]],True,ring(10,.73),.021)
# Lengthen the silhouette in mesh and rest skeleton together.
def longaxis(v):return V((v.x*1.115,v.y,v.z))
for ob in meshes:
 for v in ob.data.vertices:v.co=longaxis(v.co)
 ob.data.update()
bones={n:(longaxis(a),longaxis(c),parent) for n,(a,c,parent) in bones.items()}
legs=[(u,l,p,longaxis(a),longaxis(c),longaxis(d),fore,side) for u,l,p,a,c,d,fore,side in legs]
arm=b.data.armatures.new('AbyssDrake pursuit');rig=b.data.objects.new('AbyssDrake',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']=37;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.91'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,gape,nod,sway in [(1,'Rest',0,0,0),(12,'Breathe',0,-3,5),(25,'Threat',1,0,0),(33,'Snap',.098,7,-6),(43,'Recover',0,0,2),(49,'Stride',.28,0,0),(73,'Pursuit',.89,-3,0),(97,'Brake',.32,3,0),(105,'Look',.11,-4,-8),(121,'Rest',0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(gape);rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,nod*.67,f);rot(neck,nod*.33,f)
 rot(drip,-gape*52.14-nod,f)
 for k,r in [(tail,.39),(tip,.529),(fork,.476)]:rot(k,sway*r,f,(0,0,1))
# Stagger the far hind paw under the pelvis for the lunge.
for f in range(1,98):
 if f<49:
  for upper,shin,foot,a,c,d,front,side in legs:
   if front or side<0:continue
   amount=sin(pi*(f-1)/48)**4
   bend=-22*amount
   rot(upper,bend,f);rot(shin,-bend*.47,f);rot(foot,-bend*.53,f)
   q=Quaternion((0,1,0),math.radians(bend));r=Quaternion((0,1,0),math.radians(bend*.53))
   shift=(d-a-q@(c-a)-r@(d-c)).z+.12*sin(amount*pi)
   pb[upper].location=arm.bones[upper].matrix_local.to_3x3().inverted()@V((0,0,shift*S))
   pb[upper].keyframe_insert('location',frame=f)
  continue
 phase=2*pi*(f-49)/24 if f<=73 else 2*pi*(f-73)/12
 strength=min(1,(f-49)/5,(97-f)/5)
 for upper,shin,foot,a,c,d,front,side in legs:
  angle=side*(1 if front else -1)*strength*sin(phase)*(12 if f<=73 else 18)
  flex=max(0,side*(1 if front else -1)*cos(phase))*strength*(21 if front else 9)
  rot(upper,angle+flex*.43,f);rot(shin,-flex,f);rot(foot,-angle+flex*.57,f)
  q=Quaternion((0,1,0),math.radians(angle+flex*.43));r=Quaternion((0,1,0),math.radians(angle-flex*.57))
  shift=(d-a-q@(c-a)-r@(d-c)).z+flex*.019
  pb[upper].location=arm.bones[upper].matrix_local.to_3x3().inverted()@V((0,0,shift*S))
  pb[upper].keyframe_insert('location',frame=f)
rig.animation_data.action.name='AbyssDrake pursuit and expression study'
sc.frame_set(1)

def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.86,.89,1.04);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=True
paper=paint('Sweep','F3F7FF',.3,1.15);floor.data.materials.append(paper)
for loc,power,size,color in [((4,-5,10),960,5,(1,.86,.78)),((-6,-4,7),450,5,(.69,.8,1)),((8,3,4),430,5,(1,.87,.76)),((-3,4,10),1300,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.24
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=7
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)
hero=(16,-30,1.01);center=(-1.47,0,3.25)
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
sc.frame_set(1);view(hero,11.07,center)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(-8.39+x/S,y/S,(z)/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True

b.ops.wm.save_as_mainfile(filepath=str(out/'AbyssDrake.blend'))
if '--scene' in sys.argv:sys.exit(0)
render('Dorsal',25,hero,6.54,(-1.71,0,4.51))
render('Tail',25,hero,4.88,(-4.946,0,5.29))
render('Reference',25,hero,11.07,center)
render('Rest',1,hero,11.07,center)
if '--test' in sys.argv:sys.exit(0)
render('Side',1,(0,-29,0),11.86,center)
render('Front',1,(28,0,1),9.89,(0,0,3.33))
render('Rear',1,(-27,-2,1),9.89,(0,0,3.33))
render('Closed',1,hero,5.19,(2.19,0,3.42))
render('Bite',25,hero,5.53,(2.14,0,2.93))
render('Stride',78,hero,11.29,center)
render('Icon',25,hero,11.35,center,(158,127))
human.hide_viewport=False;human.hide_render=False
render('Scale',1,(0,-25,1),13.567,(-2.553,0,3.321))
