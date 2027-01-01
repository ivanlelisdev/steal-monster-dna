"""Non-destructive detail pass on the approved V02 cameras and models.
blender -b --factory-startup -P refine.py -- 48 1 2 ... 12
"""
import bpy as b, math, hashlib, sys, random
from math import *
from mathutils import Vector
from pathlib import Path
root=Path(__file__).resolve().parent
samples,*levels=map(int,sys.argv[sys.argv.index('--')+1:])
def paint(name,color,metal=.08,power=0,rough=.29):
 m=b.data.materials.new(name)
 rgb=tuple((int(color[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1.,)
 m.diffuse_color=rgb;m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF').inputs
 for k,a in [('Base Color',rgb),('Metallic',metal),('Roughness',rough),('Coat Weight',.22),('Emission Color',rgb),('Emission Strength',power)]:p[k].default_value=a
 return m
def mesh(label,vs,fs,m,r=.03,smooth=True):
 data=b.data.meshes.new(label);data.from_pydata(vs,[],fs);data.update()
 o=b.data.objects.new(label,data);group.objects.link(o);data.materials.append(m)
 if smooth:
  for f in data.polygons:f.use_smooth=True
 if r:
  mod=o.modifiers.new('Fillet','BEVEL');mod.width=r;mod.segments=4;mod.limit_method='ANGLE';mod.angle_limit=.38;mod.harden_normals=True
 if smooth and r:
  mod=o.modifiers.new('Surface normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 return o
def loft(name,rows,m,r=.035,smooth=True):
 k=len(rows[0]);last=k*(len(rows)-1)
 fs=[list(reversed(range(k))),list(range(last,last+k))]
 for j in range(0,last,k):
  for i in range(k):fs.append([j+i,j+(i+1)%k,j+k+(i+1)%k,j+k+i])
 return mesh(name,sum(rows,[]),fs,m,r,smooth)
def slab(x,y,z,pts,t,m,r=.055,name='Inlay',flip=1):
 pts=[(x+flip*i,z+j) for i,j in pts]
 if sum(i*l-j*k for (i,j),(k,l) in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
 return loft(name,[[(i,y+a,j) for i,j in pts] for a in [t/2,-t/2]],m,r)
def box(x,y,z,w,d,h,m,r=.06,c=0,name='Plate'):
 a=w/2;v=h/2;c=min(c,v*.94,a*.94)
 p=[(-a,-v),(a,-v),(a,v),(-a,v)] if not c else [(-a+c,-v),(a-c,-v),(a,-v+c),(a,v-c),(a-c,v),(-a+c,v),(-a,v-c),(-a,-v+c)]
 return slab(x,y,z,p,d,m,r,name)
def lathe(x,y,z,profile,m,f=False,k=48,name='Turned collar',r=.022,smooth=True):
 rows=[]
 for h,q in profile:
  rows.append([(x+q*cos(a),y-h,z+q*sin(a)) if f else (x+q*cos(a),y+q*sin(a),z+h) for a in [i*tau/k for i in range(k)]])
 return loft(name,rows,m,r,smooth)
def disc(x,y,z,q,d,m,k=32,r=.024):
 return lathe(x,y,z,[(-d/2,q),(d/2,q)],m,True,k,'Medallion',r)
def line(p,w,m,name='Trim',poly=False):
 d=b.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=8;d.bevel_depth=w;d.bevel_resolution=4;d.use_fill_caps=True
 sp=d.splines.new('POLY' if poly else 'BEZIER')
 if poly:
  sp.points.add(len(p)-1)
  for q,v in zip(sp.points,p):q.co=(*v,1)
 else:
  sp.bezier_points.add(len(p)-1)
  for q,v in zip(sp.bezier_points,p):q.co=v;q.handle_left_type=q.handle_right_type='AUTO'
 d.materials.append(m);o=b.data.objects.new(name,d);group.objects.link(o);return o
def leaf(x,y,z,dx,dy,dz,w,m):
 p=Vector((x,y,z));v=Vector((dx,dy,dz));u=Vector((-dy,dx,0)).normalized();a=v.cross(u).normalized()
 if a.y>.3:a=-a;u=-u
 rows=[]
 for t,q in [(0,.06),(.25,.78),(.46,1),(.67,.88),(.87,.49),(1,.025)]:
  rows.append([tuple(p+v*t+Vector((0,0,.59*w*q))+u*i*w*q+a*j*w*q) for i,j in [(1,0),(.51,.22),(0,.39),(-.51,.22),(-1,0),(-.5,-.14),(0,-.19),(.5,-.14)]])
 loft('Folded leaf',rows,m,.015)
def jewel(x,y,z,w,h,m):
 lathe(x,y,z,[(-h*.51,.012),(-h*.09,w),(h*.08,w*.94),(h*.52,.012)],m,False,6,'Faceted stone',0,False)
def studs(x,y,z,r=.14):
 disc(x,y,z,r*1.31,.085,black);disc(x,y-.06,z,r,.11,silver,6,.019)
def frame():
 global group,sky,steel,black,silver,white,gold,amber,glow,cyan,light,blue,green,lime,red,night,orchid,teal,body,trim,base
 group=b.data.collections.new('03 • Detailwork');s.collection.children.link(group)
 black=paint('Gaskets','14182A',.19);steel=paint('Tool steel','394258',.42);silver=paint('Titanium alloy','CED2E2',.5);white=paint('Porcelain','F6F4FF')
 gold=paint('Burnished brass','FCAC30',.53);amber=paint('Honey','FFAA0B',.08,2.2);glow=paint('Glow','FCFFFF',.08,3);cyan=paint('Ice light','1ADBFF',.13,1.3)
 blue=paint('Deep blue','1655EA');green=paint('Foliage','65BC12');lime=paint('Bud','B2EE24');red=paint('Cinnabar','EE1D19');night=paint('Amethyst','42225D');orchid=paint('Aurora','D06AFF',.21,1.8);teal=paint('Sapphire','00B6BC',.27,.31)
 body=b.data.materials.get('Enamel') or blue;trim=b.data.materials.get('Trim') or white;base=b.data.materials.get('Shadow') or steel;light=b.data.materials.get('Pulse') or cyan
 # Keep the original camera. Raise its eye to expose the top of the machinery and floor.
 c=s.camera;focus=Vector((-.14 if n==1 else -.68,0,5.42))
 v=Vector((0,-cos(.146),sin(.146)))
 c.location=focus+v*94;c.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 c.data.lens=36*94/(64.7 if n==1 else 65.9);c.data.dof.aperture_fstop=.062
 s.view_settings.exposure=-.43;s.cycles.samples=samples
 s.cycles.use_adaptive_sampling=False;s.cycles.max_bounces=6
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.62
 for o in list(s.objects):
  if o.type=='LIGHT':
   o.data.energy*=.65
  if o.name.startswith('Far'):o.scale.z=.67
  if o.name.startswith('Far') and o.location.length>1:o.location.z*=.67
  if o.name.startswith('Set') and not o.hide_render:o.hide_render=True
  if o.name.startswith('Studs') and not o.hide_render:o.location.z-=.035
 d=b.data.lights.new('Sun','SUN');d.energy=2.14;d.angle=.22;d.color=(1,.88,.77)
 o=b.data.objects.new('Sun',d);group.objects.link(o);o.rotation_euler=Vector((-1,-.5,1.7)).to_track_quat('Z','Y').to_euler()
 # Scenic layers outside the kit.
 grass=paint('Grass','83C727',0,0,.69);sky=paint('Sky wash','57BAFF',0,.84);clay=paint('Cliff','CE6633',0)
 box(0,12,-.26,220,180,.4,grass);box(0,79,19,200,1,80,sky)
 stone=paint('Pavers','D6C8B6',0)
 for i in range(12):box((i%2-.5)*.64,-4.6+i*5.64,.03,5.2,3.05,.18,stone,.07,.31)
 for j in range(25):
  x=j*5-60;y=61+sin(j)*4;h=random.uniform(.72,2.3)
  box(x,y,h/2,6.1,6,h,clay,.1)
  box(x,y,h,6.2,6.4,.51,grass,.18)
  box(x,y,h+1.69,.74,.8,3,base)
  for i in range(3):box(x,y,h+2.61+i*1.12,4.83-i,4.82-i,1.76,green if j%3 else lime,.23,.58)
 for a in (-1,1):
  for i in range(13):
   x=a*(9+3.55*i);y=42-i*1.82
   box(x,y,.76,3.77,5.51,1.52,clay,.16)
   box(x,y,1.57,3.91,5.62,.5,grass,.096)
   for j in range(5):leaf(x,y,1.89,random.uniform(-2,2),-1.4,random.random()*1.6,.48,green if j%2 else lime)

 for a in (-1,1):
  for i in range(7):
   x=a*(13+7*i);y=48-i*3.65;h=1.3+i*1.02+1.45*sin(i*4+a)
   box(x,y,h/2,8.7,11,h,clay,.18);box(x,y,h,9,11.3,.77,grass,.12)
   for j in (-1,1):
    p=x+j*1.92;q=y+random.uniform(-4,3);k=h+random.uniform(1,3)
    box(p,q,k,1.12,1.14,5,base)
    for t in range(3):box(p,q,k+2+t*1.08,5.3-t,4.8-t,1.65,green if (i+j)%4 else lime,.31,.51)
def dock():
 # End cheeks, deck reveal, separate pressure rails and recessed stair treads.
 if n==1:
  for x in (16.54,23.46):
   for side in [-1,1]:
    box(x+side*1.91,-2.28,1.91,1.18,.77,.78,blue,.14,.13)
  return
 accent=gold if n in (5,10,11,12) else trim
 shade=base if n not in (3,6,11) else steel if n==3 else white
 box(20,-4.09,.23,18.6,.78,.42,base,.08,.16)
 for a in (-1,1):
  x=20+a*5.8
  slab(x,-4.36,.95,[(-3.55,-.71),(3.61,-.71),(3.61,.47),(3.14,.93),(-2.87,.93),(-3.55,.36)],.66,shade,.095,'Wing casing',a)
  box(x,-4.74,1,6.18,.21,1.1,body,.082,.24)
  for j in [-1,1]:studs(x+j*2.68,-4.89,.99,.105)
  if n in (3,8):
   box(x,-4.92,1,4.89,.16,1,K,.056,.14)
   for j in range(-2,3):slab(x+j*.91,-5.05,1,[(-.45,-.42),(.01,-.42),(.49,.42),(.05,.42)],.086,gold,.018)
  elif n==4:
   for j in (-1,1):slab(x+j*.73,-4.96,1,[(-1,-.47),(-.27,-.47),(1,.47),(.27,.47)],.1,white,.025)
  elif n==5:
   line([(x+i*.25,-4.93,.99+.33*sin(.46*i)) for i in range(-9,10)],.094,cyan)
  elif n in (7,9):
   for j in range(-3,4):
    box(x+j*.61,-5,.97,.51,.33,1.24,steel,.08,.18)
    box(x+j*.61,-5.18,.99,.16,.1,.82,light,.044)
  else:
   box(x,-4.91,1,4.36,.23,.56,black,.082,.21)
   box(x,-5.04,1,3.81,.15,.22,light,.06)
  x=20+a*3.46
  for z,r,h,m in [(1.78,3.13,.33,body),(2.17,2.95,.14,accent),(8.54,2.93,.16,accent)]:
   lathe(x,0,z,[(-h/2,r-.08),(0,r),(h/2,r-.08)],m)
  for j in [-1,1]:
   line([(x+j*2.34,-1.04,2.71),(x+j*2.34,-1.04,8.11)],.038,white)
  if n in (2,5,10):
   lathe(x,0,9.34,[(0,2.96),(.49,2.87),(1,2.29),(1.41,1.52),(1.54,.82)],body,.0,48,'Dome')
   lathe(x,0,9.45,[(-.19,3.055),(.19,3.055)],accent)
   for j in range(-4,5):disc(x+3*sin(j*.31),-3.03*cos(j*.31),9.44,.115,.19,gold if n!=2 else trim)
  if n in (3,7,8):
   for j in (-1,1):
    line([(x+j*3.08,-.7,2.06),(x+j*3.39,-.72,5.07),(x+j*3.11,-.71,8.26)],.24,black)
    for k in range(10):lathe(x+j*(3.36-.021*abs(k-5)),-.72,3.03+k*.46,[(-.06,.289),(.06,.289)],steel,False,16)
  if n==4:
   lathe(x,0,9.41,[(0,3.01),(.53,2.99),(.98,2.47),(1.16,1.88)],red)
   for j in (-1,1):slab(x,-1.18,9.7,[(1,0),(2.55,.09),(3.67,1.31),(2.25,1.06)],.66,red,.084,'Fin',j)
 for j in (-1,1):box(20+2.26*j,-5.19,.83,.49,2.01,1.59,accent,.12,.17)
 for i in range(3):box(20,-5.99+i*.57,.39+i*.44,4.02,.31,.12,accent,.04)

def sculpt(x,a):
 # Overlapping facial planes over the original dragon, from nape to snout.
 def scale(coords,y,m,b=.05):
  slab(x,y,6.03,coords,.54,m,b,'Dragon',a)
 scale([(-1.92,3.23),(-1.53,3.76),(-.57,4.28),(.83,4.24),(1.95,3.02),(1.74,1.16),(.71,-.41),(.34,.23),(.92,2.21),(.31,3.19),(-1.03,3.01),(-1.75,2.82)],-1.76,black)
 for j in range(4):
  z=j*.63
  scale([(.1,z-.24),(.79,z+.91),(1.96,z+1.19),(1.35,z+.48)],-2.07,night if j%2 else base)
  line([(x+a*.32,-2.39,6+z),(x+a*1,-2.39,6.73+z),(x+a*1.92,-2.39,7.13+z)],.054,gold)
 scale([(-2.04,3.17),(-1.21,3.67),(-.47,4.34),(.44,4.11),(1.09,3.36),(.13,3.1),(-.91,3.03),(-1.78,2.89)],-2.32,body)
 scale([(-1.22,3.58),(-.39,3.58),(.24,4.02),(-.68,3.67)],-2.64,orchid,.014)
 scale([(-1.14,3.7),(-.19,4.49),(1.09,4.56),(.27,4.18)],-2.76,gold)
 scale([(-1.98,3.12),(-1.62,3.21),(-1.71,2.98)],-2.68,black,.016)
 scale([(-1.66,3.03),(-1.34,3.05),(-1.54,2.67)],-2.59,white,.015)
 for j in range(2):scale([(-.44+j*.33,4.03-j*.23),(1.73+j*.27,4.94-j*.68),(.54+j*.35,4-j*.24)],-2.33,gold)
def plume(x,y,z,w,a):
 # Cambered feathers with a tapered tip and separate gold rachis.
 for j in range(4):
  l=w*(1-j*.145)
  p=z-j*w*.307
  edge=[]
  rows=[]
  for k in range(12):
   u=k/11;h=(.25*u+.63*u**2)*l;v=.234*l*(sin(pi*(u*.94+.06))**.67+.017);v=max(.015,v)
   q=x+a*l*(.11+u);zz=p+h;yy=y-.11*j-.24*sin(pi*u)
   rows.append([(q,yy+b*v,zz+c*v) for b,c in [(-.42,0),(-.27,.8),(0,1),(.42,0),(0,-1),(-.3,-.61)]][::int(-a)])
   edge.append((q,yy-.21*v,zz-v))
  loft('Pearl flight',rows,white,.009)
  line(edge,.054,gold)
def dress():
 if n==1:return
 for x in [-31,-24,-16,-6.7,6.7]:
  gate=abs(x)<8;a=1 if x>0 else -1
  w=1.61 if gate else 1.23;h=6.6 if gate else 5.76
  if n==2:
   for j in range(9):
    t=j*tau/9;leaf(x,-.22,h+.42,1.52*w*cos(t),w*1.4*sin(t),-.72,w*.49,green if j%2 else lime)
   for j in [-1,1]:leaf(x,-.42,h+.1,j*.92,-.82,1.27,.52,lime)
   if gate:
    line([(x-.71*a,-1.79,.7),(x+.93*a,-1.81,2.3),(x-.68*a,-1.79,4.24)],.197,green)
    for j in range(3):leaf(x,-1.98,1+j*.97,.77*(-1)**j,-.63,.19,.42,lime)
  if n==3:
   box(x,-w,1.42,1.99*w,.59,1.77,steel,.11,.21)
   if not gate:studs(x,-w-.46,1.44,.26);studs(x,-w-.47,4.59,.25)
   else:
    box(x,-w-.33,1.42,2.11,.18,1.29,black,.06)
    for j in (-.72,0,.72):slab(x+j,-w-.46,1.42,[(-.59,-.57),(-.14,-.57),(.59,.57),(.14,.57)],.08,gold,.014)
    box(x,-w-.02,3.83,2.02,.64,2.44,steel,.1,.22)
    for z in (3.18,3.81,4.44):box(x,-w-.42,z,1.29,.24,.39,amber,.071)
  if n==4:
   slab(x,-w-.23,0,[(-1.41,.09),(-1.3,1.22),(-.56,3.84),(.94,5.01),(.45,2.96),(-.08,.79)],.37,white,.078,'Body kit',a)
   for i in (0,1):
    slab(x,-w-.52,3.52-.52*i,[(-.65,-.14),(.22,.13),(.34,.41),(-.63,.1)],.11,amber if i else white,.028,'Reflector',a)
  if n==5:
   for j in [-1,1]:
    line([(x+j*.66,-w-.22,h-.29),(x+j*1.08,-w-.22,h+.31),(x+j*.71,-w-.22,h+1.19)],.081,gold)
   for j in (-1,1):
    disc(x+j*w*.99,-w*.73,h+.33,.378,.32,gold)
    disc(x+j*w*.99,-w*.73-.17,h+.33,.204,.11,amber)
   if gate:
    line([(x,-1.83,2.03),(x-.93*a,-1.82,1.81),(x-1.24*a,-1.87,.38)],.196,gold)
  if n==6:
   slab(x,-w-.11,0,[(-1.17,0),(-.69,3.4),(-1.49,h-.3),(1.42,h-.3),(.68,3.4),(1.22,0)],.6,steel,.13,'Ice jacket')
   box(x,-w-.47,h*.53,.37,.19,2.84,cyan,.09,.16)
   for j in range(6):
    q=j*.47-1.17;lathe(x+q,-w-.19,h-.41,[(-.22,.16),(-.14,.39),(.16,.45),(.34,.34),(.47,.12)],white,False,12,'Snow bank',.026)
  if n==7:
   for j in range(3):
    z=.36+1.63*j
    slab(x,-w-.32,z,[(-w,.39),(-.54,-.28),(.68,-.23),(w,.45),(.85*w,1.49),(.25,1.82),(-.92*w,1.41)],.62,body if j%2==0 else base,.13,'Pillow basalt')
   line([(x+.23,-w-.66,.13),(x-.51,-w-.66,1.91),(x+.25,-w-.66,2.53),(x+.19,-w-.66,3.29),(x+.68,-w-.66,4.26),(x-.15,-w-.66,5.1)],.072,light,poly=True)
   line([(x+.19,-w-.66,3.29),(x-.37,-w-.66,3.1),(x-1,-w-.66,3.45)],.038,amber,poly=True)
   if gate:
    slab(x,-1.76,h,[(-1.47,-.71),(-1.38,.94),(-.43,2.04),(.62,1.92),(1.82,.23),(1.6,-1.21)],1.22,body,.139,'Volcanic shoulder',a)
    line([(x-.67*a,-2.42,h+1.7),(x-.18*a,-2.42,h+.54),(x+.6*a,-2.42,h+.19)],.073,light,poly=True)
  if n==8:
   for z in [1.11,4.12]:
    box(x,-w-.35,z,w*1.38,.52,.45,steel,.12,.14)
    studs(x-.46*w,-w-.67,z);studs(x+.46*w,-w-.67,z)
   for j in range(8):
    disc(x+.31*sin(j*3.8),-w-.55,1.55+j*.29,.045+.052*(j%2),.09,lime)
   box(x,-w-.14,h-.66,1.07,.53,.21,light,.064)
  if n==9:
   box(x,-w-.08,.58,2.13,.63,1.12,steel,.117,.24)
   box(x,-w-.43,.61,1.35,.14,.38,cyan,.07)
   for j in (-1,1):line([(x,-.48,h+1.86),(x+j*.49,-.48,h+2.09),(x+j*.74,-.48,h+1.92),(x+j*1.54,-.48,h+2.36)],.038,glow,poly=True)
  if n==10:
   for i in [-1,1]:
    line([(x+i*w*.81,-w-.26,.85),(x+i*w*.79,-w-.26,3.57),(x+i*w*1.24,-w-.26,4.52)],.084,trim)
   for j in range(4):disc(x+.47*sin(j*4),-w-.22,h*.29+j*.31,.078,.115,amber)
   if gate:line([(x+.47*sin(j*4),-w-.17,h*.29+j*.31) for j in range(4)],.032,amber,poly=True)
  if n==11:
   if gate:
    plume(x,-3.18,5.48,2.85,a)
    line([(x,-3.91,1.1),(x+.29*a,-3.91,3.28),(x+1.38*a,-3.88,5.73),(x+1.64*a,-3.8,7.12)],.154,gold)
    jewel(x,-3.92,2.87,.66,2.46,gold);jewel(x,-4.16,2.87,.45,2.01,teal)
   else:
    for sign in (-1,1):plume(x,-1.58,5.7,1.24,sign)
   jewel(x,-w-.41,2.58,.57,2.98,gold);jewel(x,-w-.74,2.58,.4,2.55,teal)
  if n==12:
   for j in range(3):
    for k in (-1,1):
     slab(x+k*.46,-w-.63,1.35+j*.96,[(0,-.71),(.54,-.06),(.52,.74),(0,.49),(-.51,.74),(-.53,-.08)],.33,night,.057,'Obsidian scale')
   if gate:sculpt(x,a)
   # Add gemstone highlights onto the original stones, centered at their apex.
   cx=x*.985
   height=7.98 if gate else 6.97
   for j in [-1,1]:
    line([(cx,-1.64,height-1.06),(cx+.84*j,-1.64,height),(cx,-1.64,height+1.09)],.034,glow,poly=True)
    line([(cx,-1.68,height+1.07),(cx+.34*j,-1.68,height),(cx,-1.68,height-1.07)],.028,cyan,poly=True)
    line([(cx,-1.71,height),(cx+.81*j,-1.71,height)],.047,cyan)
   for j in [-1,1]:
    line([(x+.13*j,-w-.88,4.26),(x+.78*j,-w-.88,4.94),(x+1.22*j,-w-.8,5.19)],.131,gold)
   if gate:
    line([(x+1.05*a,-2.51,5.1),(x+1.65*a,-2.55,6.41),(x+1.98*a,-2.51,8.53)],.159,gold)


def accents():
 if n==1:return
 for x in (-27.5,-20,-11.4):
  if n==5:
   line([(x+.42*j,-.74,1.54+.41*sin(j*.45)) for j in range(-6,7)],.13,cyan)
   for a in [-1,1]:
    for z in (1.43,3.62):
     box(x+a*2.22,0,z,.54,1,1,gold,.12)
  if n==6:
   for j in (-1,1):
    for z in (1.43,3.62):line([(x+2.81*j,-.51,z+.2),(x+1.55*j,-.51,z-.21),(x+1.15*j,-.51,z+.21)],.038,glow,poly=True)
  if n==7:
   for z in (1.43,3.62):
    line([(x+i*.51,-.46,z+.14*sin(i*5.4)) for i in range(-5,6)],.069,amber,poly=True)
  if n==12:
   for z in (1.43,3.62):
    line([(x+2.89*j,-.62,z+.18*j) for j in (-1,0,1)],.071,orchid)
 for a in (-1,1):
  x=20+3.46*a
  if n==11:
   for j in (-1,1):plume(x,-3.37,9.64,2.4,j)
   jewel(x,-3.52,9.7,.85,2.22,gold);jewel(x,-3.94,9.7,.61,1.72,teal)
  if n==12:
   jewel(x,-3.06,9.97,.98,2.48,gold);jewel(x,-3.54,10.13,.78,2.32,orchid)
   for j in [-1,1]:line([(x,-4.28,9.01),(x+j*.81,-4.28,10.12),(x,-4.28,11.27)],.042,glow,poly=True)
  if n==5:
   line([(a*4.46,-1.23,8.89),(a*4.46,-1.23,6.68)],.071,gold)
   for j in [-1,1]:line([(a*4.46+j*.32,-1.24,7.04),(a*4.46+j*.32,-1.24,6.08)],.067,gold)
   for z in (6.04,7.1):lathe(a*4.46,-1.24,z,[(-.11,.51),(.12,.51)],gold)
   lathe(a*4.46,-1.24,6.57,[(-.41,.31),(.41,.31)],amber)
def finish_pass():
 if n==1:
  for x in (-30,-22,-14,-6,6):
   q=1.22 if abs(x)==6 else 1
   disc(x,-1.49*q,2.91*q,.305*q,.09,cyan)
   disc(x-.07,-1.54*q,3.03*q,.125,.046,glow)
  return
 for a in [-1,1]:
  x=20+a*3.46
  if n==3:
   line([(x,-.81,9.77),(x+1.44*a,-.81,10.41),(x+2.85*a,-.81,10.49),(20+7.56*a,-.81,8.96),(20+7.49*a,-.81,4.22)],.34,black)
   for j in range(10):lathe(20+a*7.54,-.81,4.91+j*.37,[(-.058,.378),(.058,.378)],steel,False,24)
   for j in range(3):
    slab(20+a*7.79,-1.3,5.48+j*1.32,[(-.51,-.64),(.51,.41),(.51,.7),(-.51,-.37)],.17,body,.034,'Truss',a)
   for t in [-1,1]:studs(x+2.25*t,-3.01,9.32,.175)
   box(20+7.79*a,-1.06,5.36,1.08,.29,7.56,body,.12)
   box(20+a*8.52,-2.58,2.19,1.45,2.47,1.84,body,.23,.39)
  if n==6:
   for j in range(-6,7):
    u=j*.23;rx=x+2.91*sin(u);ry=-2.91*cos(u)
    lathe(rx,ry,9.58,[(-.19,.31),(.01,.51),(.24,.47),(.37,.25),(.42,.08)],white,False,20,'Snow pillow')
    if j%2:lathe(rx,ry,9.42,[(-.68-random.random()*.98,.017),(-.1,.19),(.04,.26)],white,False,10,'Icicle',.009)
   for j in range(5):
    t=20+(8.75-.43*j)*a
    jewel(t,-2.16,2.05+.61*sin(j*1.58),.6,3.04+.51*sin(j*1.37),cyan if j%2 else white)
   for j in [-1,1]:
    slab(a*6.7,-2,0,[(j*.79,1),(j*1.63,.41),(j*1.42,4.91),(j*.97,5.79)],.48,white,.067,'Ice buttress')
  if n==7:
   for j in [-1,1]:
    line([(x+j*2.85,-2.19,2.48),(x+j*3.21,-2.18,2.09),(x+j*3.3,-2.13,1.32)],.085,light,poly=True)
   for j in range(4):
    q=3.01+j*.69
    slab(a*q,-1,8.77-.24*j,[(-.26,-.39),(.13,-.39),(.42,.42),(.02,.42)],.22,light,.042,'Magma vent',a)
   slab(6.7*a,-2.58,2.83,[(-.78,0),(-.21,.8),(.19,.8),(.78,0)],.14,amber,.04,'Volcano')
  if n==8:
   for j in range(13):
    theta=pi*j/12
    lathe(20+a*(7.49-.77*sin(theta)),-1.77,4.18+.34*j,[(-.18,.45),(.18,.49)],night,False,20,'Flexible hose')
   box(20+7.69*a,-2.28,2.03,2.48,2.43,2.22,body,.23,.33)
   for j in (-1,0,1):box(20+7.69*a+j*.5,-3.56,2.06,.24,.19,1.42,light,.064)
  if n==9:
   slab(20+8.23*a,-.06,4.42,[(-.69,-2.96),(.91,-2.73),(.67,2.47),(-.67,3.36)],1.22,blue,.14,'Conductor',a)
   for j in range(5):box(20+8.23*a+(j-2)*.39,-3.48,1.66,.29,1.87,2.52,silver,.1,.14)
   line([(x+a*2.69,-1.63,8.4),(x+a*3.12,-1.81,7.39),(x+a*2.75,-1.92,5.91)],.118,cyan,poly=True)
  if n==10:
   for direction in [-1,1]:
    line([(x+2.76*cos(t*.0982),2.76*sin(t*.0982),9.91+direction*.95*cos(t*.0982)) for t in range(65)],.066,gold,poly=True)
  if n in (11,12):
   for q in [1.2,1.73]:
    slab(20+a*7.55,-2.36,1.23,[(-.29,0),(.39,.26),(1.11,q+.76),(.92,q+1.89),(.13,q+.81)],.81,gold if q>1.3 else trim,.095,'Guard',a)
 if n in (10,11,12):
  box(20,-5.63,1.08,3.55,.61,1.84,body,.13,.38)
  jewel(20,-6.08,1.17,.77,1.77,gold)
  jewel(20,-6.36,1.17,.54,1.38,teal if n==11 else orchid)
  for a in [-1,1]:
   line([(20+a*.53,-6.16,1.02),(20+a*1.56,-6.16,1.37),(20+a*2.07,-6.16,1.72)],.137,gold)
def run():
 global n,s,K
 src=root.parent/'v02'/('Research.blend' if n==1 else f'L{n:02}.blend')
 b.ops.wm.open_mainfile(filepath=str(src));s=b.context.scene
 s['baseline']=src.name;s['sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
 prefs=b.context.preferences.addons['cycles'].preferences
 prefs.compute_device_type='OPTIX';prefs.refresh_devices()
 for d in prefs.devices:d.use=d.type=='OPTIX'
 s.cycles.device='GPU';s.cycles.denoiser='OPTIX'
 s['original_objects']=len(s.objects)
 random.seed(31)
 frame();K=black
 dock();dress();accents();finish_pass()
 if n!=1:
  for o in group.objects:o.location.y-=24
  s.camera.location.y-=24
 for a in b.context.screen.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL'
 s.render.resolution_x=2600;s.render.resolution_y=536;s.render.resolution_percentage=100
 s.render.filepath=f'//L{n:02}.png'
 b.context.preferences.filepaths.save_version=0
 b.ops.wm.save_as_mainfile(filepath=str(root/f'L{n:02}.blend'),compress=True)
 b.ops.render.render(write_still=True)
for n in levels:run()
