"""Blender 5.3 background build. Local coordinates X right, Y into habitat, Z up."""
import bpy as b, bmesh, math, random, sys, json, os
from math import *
from mathutils import Vector as V, Matrix
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
for d in ['source','renders','exports','qa','motion']:Path(d).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]
B=b.data
s=b.context.scene
def mat(name,h,metal=0,emit=0,alpha=1):
 m=B.materials.new(name);m.use_nodes=True
 c=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=c[:3]+(alpha,)
 p=m.node_tree.nodes.get('Principled BSDF').inputs
 for k,v in {'Base Color':c,'Metallic':metal,'Roughness':.29 if metal else .39,'Emission Color':c,'Emission Strength':emit,'Alpha':alpha}.items():p[k].default_value=v
 return m
def init():
 global W,K,M,G,C,Y,A,H,D,L,T,F,P,R,X,I,Q,E,U,Z,sky,grass
 W=mat('Ceramic','F5F6FF');K=mat('Rubber','15172A');M=mat('Titanium','ACB6CC',.53);G=mat('Gilt','FFA82C',.55)
 C=mat('Ion','38FFFF',0,3);Y=mat('Lamp','FFBE32',0,3);X=mat('Jade','46E12A',0,.45)
 I=mat('Ice','52C9FF',.17,.45);Q=mat('Pearl','DAFFFF',0,1.5);E=mat('Orchid','C45AFF',.18,1);U=mat('Pool','00B8CF',.23,.45);Z=mat('Quartz','7A62FF',.2,.6)
 T=mat('Sight glass','00DFEF',.06,.26,.43);F=mat('Sap','74CA0A');P=mat('Leaf','A1E615');R=mat('Hot','FF5410',0,3)
 a,h,d,l=['255CDF F9FAFF 122C89 22EDFF','A55C29 94DB12 573023 D1FF27','FFAC04 383746 242234 FFB51C','F30D24 FFF8EA 621624 FFB340','126074 FFB246 063249 50E7FF','536D9F EEEEFF 263957 73E5FF','493142 853434 231A2D FF5B06','613576 282233 241633 ACFF04','1C55EB EDF3FF 132571 28DCFF','533078 BA80EF 291B50 FFD95D','FFFAEA FFB935 AC630B 00FFE7','2A2049 FABA36 14142C E876FF'][n-1].split()
 A=mat('Enamel',a,.19);H=mat('Trim',h,.38 if n in (5,11,12) else .08);D=mat('Shadow',d,.22);L=mat('Pulse',l,0,2)
 grass=mat('Turf','78B824');sky=mat('Sky','60BAF6',0,.6)
def begin():
 global vv,ff,mm,ms
 vv=[];ff=[];mm=[];ms=[]
def geom(pts,faces,m):
 j=len(vv);vv.extend(pts)
 if m not in ms:ms.append(m)
 for f in faces:
  ff.append(tuple(j+i for i in f));mm.append(ms.index(m))
def loft(rows,m):
 k=len(rows[0]);end=k*(len(rows)-1)
 geom(sum(rows,[]),[tuple(reversed(range(k))),tuple(range(end,end+k))]+[(j+i,j+(i+1)%k,j+k+(i+1)%k,j+k+i) for j in range(0,end,k) for i in range(k)],m)
def plate(points,y,t,m):
 loft([[(x,y+a,z) for x,z in points] for a in (-t/2,t/2)],m)
def box(x,y,z,w,t,h,m,cut=0):
 u=w/2;v=h/2;r=min(u*.95,v*.95,cut)
 p=[(-u,-v),(u,-v),(u,v),(-u,v)] if not r else [(-u+r,-v),(u-r,-v),(u,-v+r),(u,v-r),(u-r,v),(-u+r,v),(-u,v-r),(-u,-v+r)]
 plate([(x+i,z+j) for i,j in p],y,t,m)
def tube(a,b,r,m,k=12,r2=None):
 a=V(a);b=V(b);v=(b-a).normalized();u=v.orthogonal().normalized();w=v.cross(u)
 loft([[p+q*(cos(i*tau/k)*u+sin(i*tau/k)*w) for i in range(k)] for p,q in [(a,r),(b,r if r2==None else r2)]],m)
def cyl(x,y,z,r,h,m,k=24,top=None):
 tube((x,y,z-h/2),(x,y,z+h/2),r,m,k,top)
def disc(x,y,z,r,t,m,k=20):
 tube((x,y-t/2,z),(x,y+t/2,z),r,m,k)
def bar(x,z,a,c,w,y,t,m):
 u=atan2(c-z,a-x);dx=-sin(u)*w/2;dz=cos(u)*w/2
 plate([(x+dx,z+dz),(a+dx,c+dz),(a-dx,c-dz),(x-dx,z-dz)],y,t,m)
def path(p,r,m,k=8):
 for a,c in zip(p,p[1:]):tube(a,c,r,m,k)
def ball(x,y,z,r,m,k=12):
 loft([[(x+r*cos(a)*cos(i*tau/k),y+r*cos(a)*sin(i*tau/k),z+r*sin(a)) for i in range(k)] for a in [-1.54,-1.05,-.55,0,.55,1.05,1.54]],m)
def gem(x,y,z,w,h,m,lean=0):
 loft([[(x+lean*a+w*q*cos(i*tau/5),y+w*q*sin(i*tau/5),z+a*h) for i in range(5)] for a,q in [(0,.1),(.42,1),(1,.025)]],m)
def leaf(x,y,z,dx,dy,dz,w,m):
 v=V((dx,dy,dz));p=V((x,y,z));u=V((-dy,dx,0)).normalized();a=v.cross(u).normalized()
 loft([[p+v*t+V((0,0,w*q*.52))+u*w*q*i+a*w*q*j for i,j in [(-1,0),(0,.39),(1,0),(0,-.2)]] for t,q in [(0,.12),(.32,.95),(.58,1),(.84,.55),(1,.035)]],m)
def ring(x,y,z,r,tilt,m,rad=.05):
 path([(x+r*cos(i*pi/16),y+r*sin(i*pi/16),z+tilt*cos(i*pi/16)) for i in range(33)],rad,m,6)
def finish(name,bev=.05):
 me=B.meshes.new(name);me.from_pydata(vv,[],ff)
 for m in ms:me.materials.append(m)
 me.polygons.foreach_set('material_index',mm)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 if bev:
  edges=[e for e in bm.edges if e.calc_face_angle(0)>.65 and e.calc_length()>bev*2]
  bmesh.ops.bevel(bm,geom=edges,offset=bev,segments=2,affect='EDGES',clamp_overlap=True)
 bm.to_mesh(me);bm.free();me.update()
 uv=me.uv_layers.new()
 for f in me.polygons:
  i=max(range(3),key=lambda i:abs(f.normal[i]))
  for j in f.loop_indices:
   p=me.vertices[me.loops[j].vertex_index].co;uv.data[j].uv=(p[(i+1)%3]/8,p[(i+2)%3]/8)
 obj=B.objects.new(name,me);s.collection.objects.link(obj);begin();return obj
def put(obj,x=0,y=0,z=0,rot=0):
 o=obj.copy();s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler.z=rot;return o
def badge(x,y,z,r):
 plate([(x+r*a,z+r*c) for a,c in [(-.6,-.67),(-.64,-.1),(-.28,.49),(.75,.98),(.61,.02),(.25,-.58)]],y,.21,P)
 bar(x-.62*r,z-.81*r,x+.42*r,z+.53*r,.07,y-.13,.08,F)
def crest(x,y,z,r):

 if n==1:
  disc(x,y,z,r*.84,.13,W);disc(x,y-.09,z,r*.63,.13,A)
  for i in range(8):bar(x,z,x+r*cos(i*pi/4),z+r*sin(i*pi/4),.14,y-.31,.12,Q)
 elif n==2:badge(x,y,z,r)
 elif n==3:
  for i in range(8):bar(x,z,x+r*cos(i*pi/4),z+r*sin(i*pi/4),.29*r,y,.12,K)
  disc(x,y-.07,z,r*.75,.14,K);disc(x,y-.16,z,r*.31,.1,A)
 elif n==4:
  for i in range(3):
   for j in range(2):
    if (i+j)%2==0:
     a=x+(i-1)*r*.68+j*r*.22;c=z+(j-.5)*r*.56
     plate([(a-.46*r,c-.28*r),(a+.2*r,c-.28*r),(a+.5*r,c+.28*r),(a-.16*r,c+.28*r)],y,.1,W)
 elif n==5:
  path([(x+r*t,y,z+.28*r*sin(pi*t)) for t in [i/8 for i in range(-8,9)]],.09,Q)
 elif n==6:
  for i in range(6):
   t=i*pi/3;u=cos(t)*r;v=sin(t)*r
   bar(x,z,x+u,z+v,.09,y,.08,Q)
   for a in (-1,1):bar(x+.55*u,z+.55*v,x+.75*u+a*v*.21,z+.75*v-a*u*.21,.07,y,.08,Q)
 elif n==7:
  plate([(x-r,z-r*.65),(x-r*.25,z+r*.38),(x+.25*r,z+.38*r),(x+r,z-.65*r)],y,.11,R)
  for a in (-1,0,1):bar(x,z+.42*r,x+a*.65*r,z+r*(1-.25*abs(a)),.13,y,.1,Y)
 elif n==8:
  for i in range(3):
   t=i*tau/3+pi/2;a=x+.49*r*cos(t);c=z+.49*r*sin(t)
   disc(a,y,c,.52*r,.13,K);disc(a+.18*r*cos(t),y-.08,c+.18*r*sin(t),.35*r,.1,G)
  disc(x,y-.19,z,.27*r,.11,K)
 elif n==9:plate([(x+r*a,z+r*c) for a,c in [(.12,1),(-.65,-.1),(-.1,-.1),(-.41,-1),(.69,.25),(.18,.25),(.58,1)]],y,.16,Y)
 else:
  plate([(x+r*a,z+r*c) for a,c in [(0,1),(.18,.21),(.7,0),(.18,-.17),(0,-1),(-.18,-.17),(-.7,0),(-.18,.21)]],y,.12,Y)

def wings(x,y,z,w):
 for a in (-1,1):
  for j in range(3):
   h=z-j*w*.28
   plate([(x+a*w*i,h+w*t) for i,t in [(0,0),(.38,.14),(1-.1*j,.58),(.87-.1*j,.15),(.6,-.08),(.1,-.27)]],y-j*.055,.29,W)
   bar(x,h-.2*w,x+a*w*.62,h-.055*w,.085,y-.23-j*.055,.1,G)
def dragon(a):
 def poly(p,m,y=-.52):plate([(a*i,z) for i,z in p],y,.88,m)
 poly([(-1,5),(1,5),(1.88,7.6),(1.6,9),(.4,10.07),(-.9,10.06),(-1.93,9.24),(-1.98,8.78),(-1.52,8.66),(-.36,9.19),(.61,8.46),(.76,7.5)],K)
 for j in range(4):
  z=5.05+j*.72
  poly([(.37,z),(.87,z+1.23),(1.88,z+1.6),(1.55,z+.53)],A,-.74)
 poly([(-1.99,9.19),(-.55,10.32),(1.93,10.65),(.57,9.76),(-.2,9.25),(-1.61,8.92)],A,-1.02)
 for j in range(2):poly([(-.47,10-j*.42),(1.99,10.95-j*.46),(.62,9.94-j*.53)],G,-1.16)
 poly([(-1.13,9.71),(-.52,9.67),(-.23,9.94)],E,-1.52)
 poly([(-1.75,8.97),(-1.59,8.53),(-1.45,9)],W,-1.03)
def column(gate=False,a=1):
 w=2.16 if not gate else 3.24
 r=w/2;h=5.39 if not gate else 6.6;y=-r
 if n in (1,5):
  for z,t,q,m in [(.43,.86,1.28,A),(h/2,.1+h-.92,1,H if n==1 else A),(h-.46,.58,1.17,W if n==1 else G),(h,.42,1,A)]:
   cyl(0,0,z,r*q,t,m,12)
  if n==1:
   cyl(0,0,h+.36,r,.42,A,16,r*.57)
   disc(0,y, h*.51,.74*r,.29,W);disc(0,y-.2,h*.51,.58*r,.22,D);disc(0,y-.34,h*.51,.43*r,.13,L)
  else:
   ball(0,0,h+.38,r*1.23,G,16);disc(0,y-.08,h+.38,.83*r,.36,G);disc(0,y-.3,h+.38,.65*r,.18,L)
   for j in (-.3,.3):
    box(j*r,y-.44,h+.38,.09,.11,1.2*r,G);box(0,y-.44,h+.38+j*r,1.2*r,.11,.09,G)
   for j in (-1,1):disc(j*r,0,2.4,.27,.28,G)
   disc(0,y,1.58,.44,.31,G);disc(0,y-.2,1.58,.3,.13,Y)
 elif n==4:
  for q,m,t in [(1,H,0),(.74,A,-.16)]:
   plate([(a*r*i*q,z*h) for i,z in [(-1.34,0),(.9,0),(.61,.55),(1.44,.92),(.81,1),(-.7,.8)]],t,w,m)
  plate([(a*r*i,z*h) for i,z in [(-1,.74),(1.68,1.2),(1.12,.92),(-1,.62)]],0,w+.3,A)
  box(0,y-.18,.67,w*.8,.4,1.18,K,.13)
  for i in range(3):box(0,y-.46,.36+i*.31,w*.62,.11,.09,M)
  for i in range(2):bar(-r*.54,2.6+i*.45,r*.41,3+i*.45,.22,y-.24,.11,W)
 else:
  box(0,0,h*.46,w,w,h*.88,A,.26)
  for z,t,q,m in [(.34,.68,1.3,D),(.78,.23,1.16,H),(h-.65,.58,1.14,H),(h-.16,.29,1.23,D)]:
   box(0,0,z,w*q,w*q,t,m,.12)
  if n==2:
   for j in range(7):leaf(0,0,h,1.5*r*cos(j*tau/7),1.5*r*sin(j*tau/7),.9 if j%2 else .1,.51*r,F if j%2 else P)
   path([(r*sin(t),r*cos(t),.7+t*.54) for t in [i*.35 for i in range(21)]],.11*r,F)
   badge(0,y-.35,2.45,.85)
   if gate:box(0,y-.15,4.53,.76,.5,1.58,Y,.18)
  elif n==3:
   for z in (1.12,h-1.18):
    box(0,0,z,1.21*w,1.21*w,1.1,H,.13);disc(0,y*1.27,z,.23,.21,M,6)
   cyl(0,0,h+.43,.52,.8,Y,12,.42)
   if gate:
    for j in range(3):box(0,y-.2,2.45+j*.52,1.46,.48,.34,L,.07)
  elif n==6:
   for j in (-1,0,1):gem(j*.48*r,0,h-.47,.56*r,(2.65 if j==0 else 1.8)*sqrt(r),I if j else L,j*.86*r)
   box(0,y-.09,h*.54,.34,.26,h*.47,L,.17)
   box(0,0,h-.18,w*1.25,w*1.22,.49,W,.18)
  elif n==7:
   for j in range(5):bar((-1)**j*.46,.61+j*.76,(-1)**(j+1)*.46,1.37+j*.76,.115,y-.14,.12,L)
   if gate:crest(0,y-.29,3.44,.76)
  elif n==8:
   box(0,y,2.6,w*.73,.44,2.64,K,.29);box(0,y-.25,2.6,w*.52,.33,2.19,L,.21)
   for j in range(6):ball(.25*sin(j*4),y-.44,1.8+j*.28,.07,P)
  elif n==9:
   crest(0,y-.13,2.61,.98)
   for j in range(4):cyl(0,0,h+j*.33,r*(1-j*.14),.28,A);cyl(0,0,h+.16+j*.33,r*(1-j*.14),.07,C)
   ball(0,0,h+1.7,.55,M)
  elif n==10:
   crest(0,y-.19,2.8,.89);ball(0,0,h+.82,r,Z,18);ring(0,0,h+.82,r*1.52,r*.61,G,.086);ring(0,0,h+.82,r*1.25,-r*.54,Y,.042)
  elif n==11:
   wings(0,y,h-.02,1.56*r);gem(0,y-.28,h-.45,.58*r,1.57*r,U);gem(0,y,1.35,.42*r,2.16,U)
   if gate:
    ring(0,0,h+1.22,1.88,.1,Y)
    for j in (-1,1):
     for i in range(4):
      z=4.22+i*.82
      plate([(j*x,z+c) for x,c in [(0,0),(.8,.4),(2.79,1.87),(2.54,.79),(1.74,.14),(.42,-.51)]],-1.68+i*.09,.42,W)
      bar(0,z-.34,j*2.31,z+.59,.19,-1.94+i*.09,.19,G)

  else:
   for j in range(4):
    for i in (-.46,.46):gem(i*r,y,1+j*.81,.49*r,1.19,Z if j==1 else D)
   for i in (-1,1):gem(i*r*.6,0,h-.7,.39*r,1.64,G,i*.71)
   gem(0,-.18,h-.23,.79*r,2.2*r,E)
   if gate:dragon(a);ring(0,0,h+.79,1.64,.13,Y)
def rail(w):
 for j,z in enumerate((1.43,3.62)):
  if n==5:
   tube((0,0,z),(w,0,z),.34,A)
   for x in (1,w-1):tube((x-.32,0,z),(x+.32,0,z),.43,G)
  elif n in (10,11) and j:
   path([(i*w/12,0,3.15+.91*sin(i*pi/12)) for i in range(13)],.13,G)
  else:
   box(w/2,0,z,w,.56,.69,H if n==1 else I if n==6 else A,.09)
   if n in (7,9,12):box(w/2,-.309,z,w,.08,.48,L if n!=12 else C)
   for x in (1,w-1):
    box(x,0,z,.89,.88,1,D if n!=1 else A,.18);disc(x,-.51,z,.21,.17,M,8)
 if n==3:
  for x in (0,w):bar(x,1.43,w-x,3.49,.49,0,.47,A)
 if n==8:
  for z in (1.43,3.62):
   for j in range(2,int(w)-1):bar(j-.25,z-.31,j+.25,z+.31,.27,-.34,.09,G)
 if n in (3,4,6,8,12):
  box(w/2,0,.54,w,.82,.83,D,.16)
  if n in (3,8):
   for i in range(1,int(w)-1):bar(i,.19,i+.69,.9,.4,-.43,.08,G)
  else:box(w/2,-.44,.56,w*.47,.14,.14,L)
 if n==4:
  for z in (1.43,3.62):
   for j in (-.5,.5):bar(w/2+j-.32,z-.29,w/2+j+.32,z+.29,.3,-.3,.11,W)
 if n==5:
  path([(i*w/18,-.44,1.56+.38*sin(i*pi/9)) for i in range(19)],.112,Q)
 if n in (9,12):
  for z in (1.43,3.62):
   path([(i*w/12,-.45,z+sin(i*4)*.14) for i in range(13)],.061,Q,5)
 if n==10:
  for i in (-1,0,1):
   box(w/2+i*w*.21,0,2.56,.12,.14,2.05,A);crest(w/2+i*w*.21,-.23,2.66,.63 if i else 1)
 if n in (11,12):
  if n==11:wings(w/2,-.32,2.63,w*.39)
  gem(w/2,-.57,1.26,.84,2.34,G);gem(w/2,-.9,1.49,.58,1.84,U if n==11 else E)
def arch():
 if n==3:
  for a in (-1,1):
   for j in range(4):bar(a*(2.33+j*1.12),8.53-j*.24,a*(3.24+j*1.12),9.63-j*.24,.26,-.94,.28,H)
   path([(a*7,-.44,5.46),(a*6.15,-.44,6.34),(a*5.71,-.44,8.57)],.24,K)

 for a in [-1,1]:
  if n==1:
   path([(8*a,-.91,6.52),(8*a,-.91,8.18),(7.76*a,-.91,8.83),(7.16*a,-.91,9.22),(2*a,-.91,9.22)],.61,A,16)
   tube((4*a,-.91,9.22),(4.46*a,-.91,9.22),.74,M)
   continue
  for p,q in [((8,6),(6.64,8.48)),((6.64,8.48),(3,9.32)),((3,9.32),(0,9.32))]:
   disc(a*q[0],0,q[1],.78,1.63,A)
   bar(a*p[0],p[1],a*q[0],q[1],1.56,0,1.64,A)
   bar(a*p[0],p[1]-.5,a*q[0],q[1]-.5,.13,-.85,.1,L)
  if n==2:
   for j in range(7):leaf(a*(2.1+.77*j),0,10.19-.22*j,.6*a,-1.76,-1.1,.73,F if j%2 else P)
   for i in range(4):box(a*(2.73+i*1.08),-.98,8.62-.21*i,1,.38,.23,Y)
  if n==5:
   tube((a*4.4,0,7.98),(a*4.4,0,6.74),.11,K)
   cyl(a*4.4,0,6.63,.48,1,Y)
   for z in (6.06,7.18):cyl(a*4.4,0,z,.54,.17,G)
   path([(a*5,0,9.12),(a*4.7,0,10.24),(a*1,0,10.24)],.21,G)
  if n==6:
   for j in range(4):gem(a*(3+j*.79),-.38,8.9-j*.13,.29,-.94-.68*(j%2),I)
  if n==5:disc(a*4.69,-.86,9,.56,.32,G);disc(a*4.69,-1.08,9,.38,.21,Y)
  if n==4:bar(0,10.33,a*6.9,10.79,.54,-.58,.92,A)
 box(0,-.63,9.33,5.76,1.32,3.13,G if n in (2,3,5) else H,.83)
 box(0,-1.34,9.33,5.26,.25,2.68,G if n==8 else D if n in (3,7) else A,.69)
 crest(0,-1.68,9.33,1.17)

def tank():
 if n==12:
  for j in range(6):gem(2.56*cos(j*tau/6),2.56*sin(j*tau/6),9.76,.38,1.49,E if j%2 else I)
 if n==10:
  for x in (-1.7,1.7):crest(x,-2.46,1.82,.37)
 if n==6:
  for j in range(10):gem(2.6*cos(j*tau/10),2.6*sin(j*tau/10),2.17,.37,.84,W)

 for a in (-1,1):
  if n in (6,12):
   for i in range(3):gem(a*(2.51+.26*i),-1.87,1.03,.46,2.48-.56*i,I if n==6 else G,a*.36)
  if n==1:box(a*1.76,-2.35,1.82,1.34,.65,.64,A,.16)

 for z,r,h,m in [(1.79,3,.62,A),(2.24,2.83,.31,H),(2.47,2.67,.19,L),(8.36,2.72,.29,L),(8.69,2.94,.42,D),(9.22,3.05,.67,A),(9.7,2.83,.32,H)]:
  cyl(0,0,z,r,h,m,32)
 cyl(0,0,10,2.72,.54,H if n in (1,6) else A,32,2.17)
 for a in (-1,1):
  box(a*1.79,-2.34,9.21,1.13,.42,.29,L,.13)
  if n==4:bar(a*1.6,9.56,a*3.48,10.44,.45,0,1.22,A)
  if n==8:
   for j in range(-3,4):bar(j*.68-.24,8.95,j*.68+.24,9.46,.29,-3.02,.09,G)
  if n in (3,7,8):
   path([(a*1.9,1,9.6),(a*3.09,1,8.5),(a*3.19,1,3),(a*2.47,1,1.5)],.28,K)
   for j in range(14):cyl(a*3.19,1,3.26+j*.38,.33,.1,D)
 if n==2:
  for j in range(12):leaf(0,0,10.42,3.29*cos(j*pi/6),3.29*sin(j*pi/6),-.99,.92,F if j%2 else P)
 if n==3:
  box(0,1,10.72,7,1.24,.71,A)
 if n==5:
  cyl(0,0,10.17,2.64,.92,A,24,1.2)
  for a in (-1,1):
   disc(a*2.36,-1.84,3.8,.66,.48,G);disc(a*2.36,-2.12,3.8,.51,.1,W)
   bar(a*2.36,3.8,a*2.36+.28,4.08,.082,-2.25,.08,K)
  for j in range(16):ball(2.91*cos(j*pi/8),2.91*sin(j*pi/8),9.17,.13,G)
 if n==6:
  for j in range(11):gem(2.75*cos(j*tau/11),2.75*sin(j*tau/11),9.63,.23,-.56-j%3*.23,W)
 if n==7:
  for j in range(20):box(3.03*cos(j*pi/10),3.03*sin(j*pi/10),9.21,.19,.19,.47,R)
 if n==10:ring(0,0,10,2.47,.76,G,.094);ball(0,0,9.79,1.39,Z)
 if n in (11,12):
  if n==11:wings(0,-2.6,9.84,2.86)
  else:
   for j in range(9):gem(2.54*cos(j*tau/9),2.54*sin(j*tau/9),9.06,.64,1.57,G)
  gem(0,-2.78,8.88,.65,1.94,U if n==11 else E)
 if n in (4,5,6,9):crest(0,-3.12,9.45,.65)
 box(0,-2.89,1.47,2.02,.27,.69,K,.15)
def stage(count):
 w=7*count+1.54
 for z,d,h,m in [(.24,8,.48,D),(.67,7.91,.55,A),(1.04,7.89,.21,L),(1.32,8,.39,H)]:box(0,0,z,w,d,h,D if n>=10 and z>1.2 else m,.17)
 for a in (-1,1):
  box(a*(w*.5-.48),0,.8,.94,8.17,1.55,A,.21)
  box(a*(w*.5-.48),-4.13,.81,.56,.11,.73,L,.12)
 for j in range(count):
  x=7*(j-(count-1)*.5)
  for i in range(3):box(x,-5.31+i*.51,.235+i*.45,3.34,.76,.46,W if n in (1,4,6,9,11) else M,.11)
  for a in [-1,1]:box(x+2.46*a,-4.05,.72,1.16,.23,.38,L,.09)
 for a in [-1,1]:
  x=a*(w/2-.29)
  if n in (1,3,5,7,8):
   path([(x,0,1.46),(x,0,4.49),(x-.51*a,0,5.14),(x-1.8*a,0,5.14)],.38,A if n==1 else G if n==5 else D)
   cyl(x,0,1.86,.54,.32,M)
  if n in (6,11,12):gem(x,0,1.37,.82,2.76,I if n==6 else G,-a*.71)
  if n==2:
   for j in range(5):leaf(x,0,2.34,1.39*cos(j*tau/5),1.39*sin(j*tau/5),-.64,.58,P)
  if n==3:box(x,1,6,.66,.83,9.61,A)
  if n==7:
   for i in range(3):gem(x,0,1.33,.87,2.62-i*.48,D,a*i*.42)
  if n==9:crest(x,-.57,4.81,1.98)
def make(name,fun,*a,bevel=.052):
 fun(*a);return finish(name,bevel)
def dna():
 for a in [-1,1]:
  path([(a*.93*sin(t*.14),a*.93*cos(t*.14),2.61+t*.084) for t in range(67)],.095,C if n<7 else L,6)
 for j in range(16):
  t=j*4+2;u=.93*sin(t*.14);v=.93*cos(t*.14);z=2.61+t*.084
  tube((-u,-v,z),(u,v,z),.033,Q,5)
 for j in range(16):
  ball(1.82*cos(j*4),1.82*sin(j*4),2.74+j*.34,.057+.04*(j%3),Q,6)
def setup():
 global cam,s
 s.render.use_persistent_data=True;s.render.engine='CYCLES';s.cycles.samples=36;s.cycles.use_denoising=True
 prefs=b.context.preferences.addons['cycles'].preferences;prefs.compute_device_type='OPTIX'
 prefs.refresh_devices()
 for d in prefs.devices:d.use=d.type=='OPTIX'
 s.cycles.denoiser='OPTIX'
 s.cycles.device='GPU';s.cycles.max_bounces=3;s.cycles.transparent_max_bounces=8
 s.view_settings.view_transform='Khronos PBR Neutral'
 s.world=B.worlds.new('Sky');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.69,.83,1,1)
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
 for i,(xyz,power) in enumerate([((-22,-30,42),2.32),((20,24,34),1.76)]):
  light=B.lights.new('Key' if not i else 'Rim','SUN');light.energy=power;light.angle=.22
  o=B.objects.new(light.name,light);s.collection.objects.link(o);o.rotation_euler=V(xyz).to_track_quat('Z','Y').to_euler()
 cam=B.objects.new('Camera',B.cameras.new('Front'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.clip_end=500
def view(x,y,z,w,pitch=.102,yaw=0):
 cam.data.ortho_scale=w
 vec=V((sin(yaw)*cos(pitch),-cos(yaw)*cos(pitch),sin(pitch)))
 cam.data.type='PERSP' if pitch<.4 else 'ORTHO'
 cam.data.lens=36*94/w;cam.data.dof.use_dof=pitch<.4;cam.data.dof.focus_distance=94;cam.data.dof.aperture_fstop= .063
 cam.location=V((x,y,z))+vec*94;cam.rotation_euler=vec.to_track_quat('Z','Y').to_euler()
def render(file,w,h):
 s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
 s.render.filepath=str(base/file)+'.png';b.ops.render.render(write_still=True)
def backdrop():
 box(0,0,-.37,192,190,.6,grass)
 for j in range(6):box(.38*(-1)**j,-28+j*5.73,.01,5.73,2.32,.18,W,.08)
 box(0,88,20,250,1,85,sky)
 bark=mat('Bark','875234');gold=mat('Maple','FF8417');jade=mat('Grove','3DA832')
 for i in range(19):
  x=i*7-63;y=61+5*sin(i);z=1.43+.87*sin(i*1.5)
  box(x,y,z/2,8,8,z,bark);box(x,y,z,8.2,8.2,.85,F)
  cyl(x,y,z+2,.86,5,bark,7)
  for j in range(3):box(x,y,z+4+j*1.52,7-j*1.5,6-j,2.5,gold if i%3==1 else jade,.62)
 return finish('Set',.06)
def turf():
 for i in range(-36,37):
  for j in range(-32,-18):
   cyl(i,j,-.035,.27,.13,grass,8)
 return finish('Studs',0)
def build():
 global depth,parts,mods
 b.ops.wm.read_factory_settings(use_empty=True)
 global s
 s=b.context.scene
 init();setup();begin()
 depth=36+12*((n-1)//3)
 parts={}
 def part(key,fun,*a,bv=.05):
  parts[key]=make(key,fun,*a,bevel=bv)
 part('Sill',box,4,0,.115,8,.75,.23,D)
 part('FencePost',column);part('Rail08',rail,8);part('Rail04',rail,4)
 for a,k in [(-1,'GateL'),(1,'GateR')]:part(k,column,True,a)
 if n<10:part('Arch',arch)
 part('Tube',tank);part('Glass',cyl,0,0,5.41,2.52,5.88,T,40,bv=0)
 part('Sample',dna,bv=0);part('Scan',ring,0,0,0,2.39,0,X,.073,bv=0)
 for c in range(1,4):part('Dock'+str(c),stage,c)
 for i in range(12):
  t=i*.52;ball(1.33*sin(t),-.96*cos(t),.34+i*.24,.064,Y if n in (2,3,7,10,11) else L,6)
 if n==9:
  path([(j*.37,-.59,.19*sin(j*15)) for j in range(-8,9)],.042,C)
 parts['FX']=finish('FX',0)
 box(0,0,1.52,2.69,1.4,2.97,H,.27);box(0,-.74,2.14,2.38,.21,1.38,K,.17)
 box(0,-.87,2.14,2.08,.13,1.09,X,.13)
 for j in (0,1):box(0,-.96,2.14,.26 if j else .87,.08,.87 if j else .26,W)
 parts['Console']=finish('Console')
 for o in parts.values():o.hide_render=True;o.hide_set(True)
 mods=[]
 def use(key,x,y,rot=0,z=0):
  o=put(parts[key],x,y,z,rot);o.hide_render=False;o.hide_set(False);mods.append(o);return o
 for a in (-1,1):
  use('GateL' if a<0 else 'GateR',8*a,-24)
  for j in range(0,depth,8):
   use('FencePost',32*a,-24+j,a*pi/2)
   use('Rail08' if depth-j>=8 else 'Rail04',32*a,-24+j+(min(8,depth-j) if a<0 else 0),a*pi/2)
 for x in [-32,*range(-28,29,8),32]:
  use('FencePost',x,depth-24,pi)
  if x>-32:use('Rail04' if x in (-28,32) else 'Rail08',x,depth-24,pi)
 for x in (-32,-24,-16):use('Rail08',x,-24)
 for x in (-24,-16):use('FencePost',x,-24)
 for x in (8,16,24):use('Sill',x,-24)
 for c in (1,2):
  for x in range(8,8+8*(3-c),8):
   use('Rail08',x,-24)['filler']=c
   use('FencePost',x+8,-24)['filler']=c
 if n<10:use('Arch',0,-24)
 for x in (25,18,11):
  for key in ('Tube','Glass','Sample','Scan'):use(key,x,-16,z=5 if key=='Scan' else 0)
 for c in (1,2,3):use('Dock'+str(c),25-3.5*(c-1),-16)
 for a in (-1,1):use('FX',a*8,-24,z=5.6 if n<10 else 6.4)
 use('Console',21.5,-20.68)
 backdrop();turf()
def state(c):
 for o in mods:
  key=o.name.split('.')[0]
  if key in ('Tube','Glass','Scan','Sample') or key.startswith('Dock'):
   if 'restX' not in o:o['restX']=o.location.x
   o.location.x=o['restX']+1.78
  if key.startswith('Dock'):o.hide_render=key!='Dock'+str(c)
  if key in ('Tube','Glass','Sample','Scan'):o.hide_render=o.location.x<26-7*(c-1) or key=='Scan'
  if 'filler' in o:o.hide_render=o['filler']!=c
  if key=='Console':o.hide_render=c==3;o.location.x=23.28 if c==2 else 29.54
  o.hide_set(o.hide_render)
def shots():
 state(2);view(0,-22,5.46,70)
 render('renders/'+tag,2480,520)
 s.cycles.samples=14
 for c in (1,2,3):
  state(c);view(20,-17,5.4,32,.23,.16)
  render('qa/'+tag+'dock'+str(c),660,322)
 state(2);view(0,-21,5,73,.24,pi+.14);render('qa/'+tag+'rear',1040,302)
 view(-17,-24,4.15,17,.26,-.35);render('qa/'+tag+'joint',660,422)
 view(0,-24,5.6,23,.1,-.16);render('qa/'+tag+'gate',780,448)
 view(0,-22,5.46,70)
 s.world.node_tree.nodes['Background'].inputs[1].default_value=.09
 for a in B.lights:a.energy*=.075
 sky.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.01
 render('qa/'+tag+'night',1120,242)
def plan():
 state(3)
 for o in mods:
  if o.name.startswith('Console'):o.hide_render=False
 box(-21,-17,.52,8,11,1,D,.33);box(-21,-17,1.04,6.5,10,.14,K)
 for a in (-1,1):box(-21+a*3.74,-17,1.31,.54,10,.55,C)
 for j in range(3):box(-21,-20+j*3,1.15,5,.41,.14,W)
 box(0,-14,2.5,2,1.5,3,A);box(0,-14,4.55,1.48,1.42,1.48,G)
 for a in (-1,1):box(a*.55,-14,.92,.92,1,1.84,K);box(a*1.52,-14,2.47,.94,1.08,2.9,A)
 for x,y in homes():
  cyl(x,y,.2,4.1,.33,D,24);cyl(x,y,.45,3.86,.22,L,24);cyl(x,y,.63,3.52,.21,A,24)
  box(x,y+3,1,5.6,1.15,.19,W)
 finish('Clearance proxies',.04)
 view(0,12,0,92,pi/2);render('qa/'+tag+'plan',740,810)
 view(0,8,1,97,.93,.29);render('qa/'+tag+'plot',860,790)
def homes():
 rows=ceil((n+2)/4)
 return [(x,-3+(depth-30)*(j+.28)/(rows-.38)) for j in range(rows) for x in (-22,-8,8,22)][:n+2]
for level in args[1:]:
 n=int(level);tag=f'L{n:02}'
 build();state(2);view(0,-22,5.46,70)
 if mode=='final':
  shots()
  for a in B.lights:a.energy/=.075
  s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
  sky.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.6
  plan()
 elif mode=='test':shots()
 else:render('qa/'+tag+mode,1280,260)
