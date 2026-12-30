import bpy as b, os, subprocess, sys, math, numpy as np, bmesh
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
T=Path(os.environ['TEMP'])
data=subprocess.check_output([os.environ['LOCALAPPDATA']+'/Programs/Blood/bin/blood.exe','run','main.blood'],cwd=D/'profiles',text=True).splitlines()
assert data.pop(0)=='@sole'
X,H=np.array([l.split() for l in data],float).T
assert len(X)==127 and np.all(np.diff(X)>0) and np.isfinite(H).all()
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
k=19*.28/519
def xyz(x,y,z):return ((x-181)*k,y*k,z*k)
def mat(name,h,r=.34):
 m=b.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF'];m.diffuse_color=p.inputs['Base Color'].default_value=(*( (v/255)**2.2 for v in bytes.fromhex(h)),1)
 p.inputs['Roughness'].default_value=r
 return m
blue=mat('Lagoon','00cbff');white=mat('Porcelain','ebebf3');rubber=mat('Tread','0954ab',.55);inside=mat('Lining','036194');clay=mat('Clay','bbbbbb');lip=mat('Piping','21ddff')
def mesh(name,rows,m,sub=2):
 n=len(rows[0]);v=[xyz(*a) for row in rows for a in row]
 f=[(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j) for i in range(0,len(v)-n,n) for j in range(n)]+[tuple(range(n)),tuple(range(len(v)-n,len(v)))]
 a=b.data.meshes.new(name);a.from_pydata(v,[],f);assert not a.validate()
 bm=bmesh.new();bm.from_mesh(a);assert all(e.is_manifold for e in bm.edges);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(a);bm.free()
 o=b.data.objects.new(name,a);s.collection.objects.link(o);a.materials.append(m)
 for p in a.polygons:p.use_smooth=True
 mod=o.modifiers.new('Limit surface','SUBSURF');mod.levels=mod.render_levels=sub
 return o
xs=[102,103,106,112,124,142,165,180,190,198,205,216,235,255,275,295,315,329,340,348,352,354]
ws=[2,14,25,34,39,40,38,37,37,38,39,40,43,46,48,49,47,42,34,24,14,2]
tops=[61,78,91,99,105,107,94,96,104,121,120,115,106,98,90,84,82,80,76,70,66,63]
def z(x):return np.interp(x,X,H)
def w(x):return np.interp(x,xs,ws)
for name,l,h,m,off in [('Tread',0,9,rubber,1),('Wrap',8,33,white,2)]:
 rows=[]
 for x,r in zip(xs,ws):
  a=r+off
  rows.append([(x-max(0,x-348)*(1-u/33)**3,t*a,z(x)+u+max(0,1-(x-102)/14)**2*max(0,13-u)) for t,u in [(-.8,l),(-1,l+1),(-1,l+3),(-1,h-2),(-.99,h),(-.8,h),(.8,h),(.99,h),(1,h-2),(1,l+3),(1,l+1),(.8,l)]])
 mesh(name,rows,m)
rows=[]
for x,r,h in zip(xs,ws,tops):
 l=z(x)+29;d=np.interp(x,[102,112,124,165,180,190,198],[0,0,44,46,40,0,0])
 half=[(-.84,l-1),(-1,l+2),(-1.01,l+.42*(h-l)),(-.93,l+.78*(h-l)),(-.78,h-3),(-.66,h),(-.56,h),(-.49,h-d*.1),(-.45,h-d),(-.32,h-d+.5)]
 rows.append([(x-max(0,x-340)*.12*((u-l)/max(6,h-l))**2,t*r,u) for t,u in half+[(-t,u) for t,u in half[::-1]]])
o=mesh('Quarter and vamp',rows,blue);o.data.materials.append(inside);o.data.materials.append(lip)
for p in o.data.polygons:
 i,j=divmod(p.index,20)
 if 3<=i<=7 and 7<=j<=11:p.material_index=1
 elif 2<=i<=8 and j in (4,5,6,12,13,14):p.material_index=2
def oval(x,y,h,a,c):
 return [(x,y+a*math.cos(t),h+c*math.sin(t)) for t in np.arange(12)*math.pi/6]
for i,x in enumerate([225,245,265,289]):
 rows=[]
 for u in [-6,-5,-4,4,5,6]:
  a=x+u;h=np.interp(a,xs,tops);r=w(a)
  path=[(-.87,-9),(-.91,-6),(-.84,-2),(-.68,3),(-.5,5),(0,5),(.5,5),(.68,3),(.84,-2),(.91,-6),(.87,-9)]
  rows.append([(a,t*r,h+v-(1 if abs(u)>4 else 0)) for t,v in path]+[(a,t*r*.89,h+v-6) for t,v in path[::-1]])
 mesh('Lace '+str(i),rows,white)
for i in range(3):
 rows=[]
 for t in [0,.02,.08,.35,.65,.94,.98,1]:
  x=207+i*23+21*t;h=46-2*i+t*(38-i*2)
  rows.append([(x+u,-w(x+u)*(1-.13*t*t)+v,h-u*.17) for u,v in [(-6,6),(-6,-1),(-5,-2),(5,-2),(6,-1),(6,6)]])
 mesh('Speed '+str(i),rows,white).modifiers.new('Pair','MIRROR').use_axis=(False,True,False)
for i,(x0,y0,x1,y1) in enumerate([(8,8,131,52),(16,43,132,75),(30,77,133,94)]):
 rows=[]
 for t in [0,.014,.045,.115,.25,.55,.79,.94,1]:
  x=x0+(x1-x0)*t;h=143-y0+6*(1-t)**4+5*t-(y1-y0)*(.6*t+.4*t**.55)
  a=np.interp(t,[0,.02,.1,.22,.8,1],[1,9,15,17,17,13])
  rows.append(oval(x,-44+i*.7,h,min(a,8),a))
 mesh('Plume '+str(i),rows,white)
mesh('Wing socket',[oval(x,-44,143-y,a,c) for x,y,a,c in [(81,107,1,1),(87,111,6,9),(108,108,10,14),(120,78,11,39),(136,71,10,37),(146,63,7,22),(148,64,1,2)]],white)
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=True;s.render.film_transparent=True
s.world=b.data.worlds.new('Sky');s.world.color=(.48,.53,.64)
s.view_settings.view_transform='Standard'
def aim(o):o.rotation_euler=(Vector((0,0,.7))-o.location).to_track_quat('-Z','Y').to_euler()
for loc,p in [((-3,-4,6),235),((4,2,4),240)]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=p;o.data.size=4;aim(o)
b.ops.object.camera_add();c=s.camera=b.context.object;c.data.type='ORTHO';c.data.ortho_scale=3.85
s.render.resolution_x=768;s.render.resolution_y=384
def render(n,loc):
 c.location=loc;aim(c);s.render.filepath=str(T/(n+'.png'));b.ops.render.render(write_still=True)
c.data.ortho_scale=4.06
P=D.parent/'review';P.mkdir(exist_ok=True)
s.render.resolution_x=2048;s.render.resolution_y=1024;s.cycles.samples=10
T=P
render('side',(0,-10,.7))
render('angle',(6,-10,4))
render('back',(-7,9,5))

c.location=(0,-10,.7);aim(c)
s.render.filepath="//../review/side.png"
b.ops.wm.save_as_mainfile(filepath=str(D/'Wing.blend'),compress=True)
b.ops.wm.open_mainfile(filepath=str(D/'Wing.blend'))
print(len([o for o in b.context.scene.objects if o.type=='MESH']))

