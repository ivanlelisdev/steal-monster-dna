import bpy as b, bmesh, math, sys
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from pathlib import Path
out=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(out/'SurfaceBase.blend'))
sc=b.context.scene;rig=sc.objects['Cryorex'];cam=sc.camera;floor=sc.objects['Studio floor'];S=.321
sc.frame_set(1)
for o in list(rig.children):
 if o.name.startswith(('Forelimb','Current','Lightning')):b.data.objects.remove(o,do_unlink=True)
o=sc.objects['Core'];old=o.data
pts=[v.co.copy() for v in old.vertices]
weights=[{o.vertex_groups[g.group].name:g.weight for g in v.groups} for v in old.vertices]
faces=[];slots=[]
for f in old.polygons:
 if 48 in f.vertices[:] or 53 in f.vertices[:]:continue
 faces.append(tuple(f.vertices));slots.append(f.material_index)
def appendrow(prev,row,w,m):
 start=len(pts);pts.extend(row);weights.extend([w]*len(row));ids=list(range(start,len(pts)))
 if prev:
  for j,i in enumerate(prev):
   faces.append((prev[j-1],i,ids[j],ids[j-1]));slots.append(m)
 return ids
for s,l in [(1,'.L'),(-1,'.R')]:
 hi,mi,lo=(1,0,11) if s>0 else (4,5,6)
 prev=[36+lo,48+lo,60+lo,60+mi,60+hi,48+hi,36+hi,36+mi]
 upper='UpperArm'+l;wrist='Wrist'+l
 for i,(x,y,z,r,d,t,a,weight) in enumerate([
 (.528,.852,2.365,.385,.464,.15,0,{'Spine':.58,'Neck':.26,upper:.16}),
 (.567,.972,2.389,.344,.347,.49,0,{'Spine':.38,'Neck':.09,upper:.53}),
 (.54,1.047,2.274,.296,.28,1.026,0,{'Spine':.11,upper:.89}),
 (.46,1.079,2.085,.24,.241,1.39,.04,{upper:1}),
 (.456,1.096,1.949,.226,.209,1.57,.62,{upper:.78,wrist:.22}),
 (.552,1.109,1.879,.207,.208,1.57,1.19,{upper:.28,wrist:.72}),
 (.727,1.119,1.901,.18,.183,1.57,1.698,{wrist:1}),
 (.928,1.112,1.966,.163,.164,1.57,1.76,{wrist:1}),
 (1.084,1.092,1.974,.12,.142,1.57,1.556,{wrist:1})]):
  u=V((math.cos(a),0,math.sin(a)));v=V((0,s*math.sin(t),math.cos(t)))
  row=[(V((x,s*y,z))+r*math.cos(j*math.pi/4)*u+d*math.sin(j*math.pi/4)*v)*S for j in range(-3,5)]
  prev=appendrow(prev,row,weight,0 if i<1 else 2)
 faces.append(tuple(prev));slots.append(2)
for ob in rig.children:
 if ob.name.startswith(('Knuckle','Hook claw')):
  for v in ob.data.vertices:
   v.co.y+=math.copysign(.08*S,v.co.y);v.co.z+=.061*S
def make(o,n,pts,faces,weights,slots,mats):
 me=b.data.meshes.new(n);me.from_pydata(pts,[],faces);me.update()
 for m in mats:me.materials.append(b.data.materials[m])
 for p,i in zip(me.polygons,slots):p.material_index=i;p.use_smooth=len(p.vertices)==4
 o.data=me
 for i,w in enumerate(weights):
  for k,t in w.items():(o.vertex_groups.get(k) or o.vertex_groups.new(name=k)).add([i],t,'REPLACE')
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[x for x in bm.verts if not x.link_edges],context='VERTS')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)
 bm.to_mesh(me);bm.free();me.update()
 return me
for mod in list(o.modifiers):
 if mod.type!='ARMATURE':o.modifiers.remove(mod)
me=make(o,'Pectoral girdle',pts,faces,weights,slots,['Ocean','Ventral','Shale'])
me.calc_loop_triangles()
pts=[v.co.copy() for v in me.vertices];tri=[tuple(t.vertices) for t in me.loop_triangles]
tree=BVHTree.FromPolygons(pts,tri,all_triangles=True)
from mathutils.interpolate import poly_3d_calc
for s in (1,-1):
 route=[(.87,3.38),(.812,3.154),(.943,2.94),(.848,2.789),(.622,2.697),(.534,2.566),(.551,2.395),(.482,2.278),(.529,2.203)]
 points=[];ww=[]
 for (x,z),(xx,zz) in zip(route,route[1:]):
  for j in range(5):
   t=j/5
   p,normal,idx,_=tree.ray_cast(V((x+t*(xx-x),s*2,z+t*(zz-z)))*S,V((0,-s,0)))
   if p is None:continue
   w={}
   for i,c in zip(tri[idx],poly_3d_calc([pts[q] for q in tri[idx]],p)):
    for g in me.vertices[i].groups:
     k=o.vertex_groups[g.group].name;w[k]=w.get(k,0)+g.weight*c
   points.append(p+normal*.001);ww.append(w)
 a=b.data.objects.new('Shoulder current',b.data.meshes.new('Current'));sc.collection.objects.link(a)
 pts0=pts;pts=[];weights=[];slots=[];faces=[];prev=None
 for i,p in enumerate(points):
  u=points[min(i+1,len(points)-1)]-points[max(0,i-1)]
  v=u.cross(V((0,s,0))).normalized();u=u.normalized().cross(v)
  prev=appendrow(prev,[p+(v*math.cos(j*math.pi/3)+u*math.sin(j*math.pi/3))*.007 for j in range(6)],ww[i],0)
 faces.extend([tuple(range(6)),tuple(prev)]);slots.extend([0,0])
 make(a,'Cold pulse',pts,faces,weights,slots,['Veins']);a.parent=rig;a.modifiers.new('Skin','ARMATURE').object=rig;pts=pts0
b.ops.object.select_all(action='DESELECT')
for m in rig.children:m.select_set(True)
b.context.view_layer.objects.active=o;b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT');b.ops.uv.smart_project(angle_limit=1.16,island_margin=.002);b.ops.object.mode_set(mode='OBJECT')
b.ops.object.select_all(action='DESELECT');rig.select_set(True);b.context.view_layer.objects.active=rig
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Cryorex.blend'))
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 floor.hide_render=False
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (720,540)
  sc.cycles.samples=6 if n=='Reference' else 2
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(18,-25,1);center=(-.25,0,2.176)
render('Reference',34,hero,7.3,center,(640,480))
if '--quick' in sys.argv:sys.exit()
human=next(c for c in b.data.collections if c.name.startswith('Scale guide'))
for name,f,v,w,t in [('Neutral',1,hero,7.7,center),('Front',34,(25,0,1),6.59,(0,0,2.112)),('Side',34,(0,-25,1),8.2,center),('Rear',1,(-25,0,1),6.59,(0,0,2.112)),('Face',1,(19,-22,2),3.88,(1.86,0,3.54)),('Open',34,(17,-24,1),3.99,(1.8,0,3.42)),('Combat',12,(19,-19,2),7.36,center),('Icon',34,hero,7.3,center),('Top',1,(0,-.001,28),8.9,center),('QuarterRear',1,(-19,-22,5),8.6,center),('Stride',71,hero,7.7,center),('Scale',1,(0,-24,1),11.8,(-1.2,0,2.77))]:
 if name=='Scale':human.hide_viewport=False;human.hide_render=False
 render(name,f,v,w,t,(144,108) if name=='Icon' else (600,450))
