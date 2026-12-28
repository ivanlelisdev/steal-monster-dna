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
  if h=='F6F8FF':p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=.91
  if h=='C4FB08':
   p.inputs['Emission Color'].default_value=c;p.inputs['Emission Strength'].default_value=.24
  mats[h]=m
 return mats[h]
def empty(name,loc,parent=None):
 o=b.data.objects.new(name,None);sc.collection.objects.link(o);o.parent=parent;o.location=loc;o.empty_display_size=.16
 return o
root=empty('Abyss Drake',(0,0,0));root['species']=37
def joint(n,p):
 global j
 j=empty(n,p,root)
def obj(n,vs,fs,h,bev=0):
 me=b.data.meshes.new(n);me.from_pydata([V(v)-j.location for v in vs],[],fs);me.update()
 o=b.data.objects.new(n,me);sc.collection.objects.link(o);o.parent=j;me.materials.append(mat(h))
 if bev:
  mod=o.modifiers.new('Edge light','BEVEL');mod.width=bev;mod.segments=2;mod.limit_method='ANGLE';mod.angle_limit=.58
 return o
def tube(n,path,h,N=12,bev=.025,axis=(0,1,0)):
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
def orb(n,p,r,h,sub=4):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=sub);o=b.context.object;o.name=n;o.parent=j;o.location=V(p)-j.location;o.scale=r;o.data.materials.append(mat(h));return o

import sys, tempfile
violet='533996';iris='764ECD';blue='2854A7';deep='302358';teal='039BAC';light='83F688'
lime='ADE936';acid='C4FB08';ink='151023';ivory='FFF1D3'
def sweep(name,path,h,axis=(0,1,0)):
 o=tube(name,path,h,24,0,axis)
 o.modifiers.new('Contour','SUBSURF').levels=2
 return o
def fin(name,a,control,tip,trail,end,width,h=violet,web='65E346'):
 # Quadratic rails and a cambered, tapered membrane
 def bez(a,c,e,t):return V(a)*(1-t)**2+V(c)*2*t*(1-t)+V(e)*t*t
 vs=[];fs=[];rail=[]
 for i in range(25):
  t=i/24
  p=bez(a,control,tip,t);q=bez(end,trail,tip,t)
  rail.append((*p,width*(1-t)**.7+.009))
  for k in range(9):
   u=k/8
   vs.append(p.lerp(q,u)+V((0,width*sin(pi*u)*(1-t),0)))
   l=len(vs)-1
   if i and k:fs.append((l-10,l-9,l,l-1))
 o=obj(name,vs,fs,web)
 o.modifiers.new('Membrane','SOLIDIFY').thickness=width*.22
 o.modifiers.new('Rounded margin','BEVEL').width=width*.085
 sweep(name+' leading edge',rail,h)
 for line in (2,5):
  sweep(name+' vein',[(*vs[i*9+line],.011+width*.128*(1-i/24)) for i in range(23)],light)
 sweep(name+' trailing edge',[(*vs[i*9+8],.01+.026*(1-i/24)) for i in range(25)],web)

joint('Body',(0,0,2.75))
sweep('Trunk',[(-3,0,2.54,.48,.55),(-2.5,0,2.5,1,.99),(-1.5,0,2.62,1.13,1.06),(0,0,2.85,1.24,1.17),(1.5,0,3.25,1.44,1.34),(2.55,0,3.6,1.07,1.08),(3.3,0,3.6,.65,.7)],deep)
sweep('Belly',[(-2.95,0,2.33,.48,.45),(-2,0,2.16,.9,.67),(0,0,2.22,1.15,.72),(1.6,0,2.65,1.29,.91),(3.38,0,3.35,.89,.74)],'91CF43')
for i,(x,z,r) in enumerate([(-2.06,2.67,.94),(-.96,2.81,1.04),(.19,3.09,1.17),(1.32,3.39,1.27),(2.25,3.62,1.09)]):
 sweep('Mantle',[ (x-1.14,0,z-.28,r*.47,.49),(x-.62,0,z-.08,r,.94*r),(x+.42,0,z+.06,r*1.09,r),(x+.56,0,z+.07,r*.97,.93*r)],violet if i%2==0 else '493492')
for d in [-1,1]:
 for i in range(3):
  # A short row of luminous lateral-line markings behind the gills.
  orb('Photophore',(-.99-i*.29,d*(1.12-.033*i),3.039-.085*i),(.095-.012*i,.051,.047),'50E990').rotation_euler.y=-.35
joint('Back',(1,0,3.85))
fin('Sail',(2.21,0,4.05),(1.73,0,6.1),(-1.32,0,6.78),(.62,0,5.78),(-.53,0,3.82),.29,violet,'91DD14')
fin('Spine',(.05,0,3.97),(-.35,0,5.12),(-2.39,0,5.1),(-1.53,0,4.79),(-1.56,0,3.42),.19,blue)
fin('Spine',(-1.18,0,3.42),(-1.59,0,4.28),(-2.68,0,4.23),(-2.26,0,3.95),(-2.36,0,3.21),.14,teal)
joint('Tail',(-2.35,0,2.58))
curve=[(-2.25,0,2.59,.9),(-3.54,.27,2.37,.82),(-4.88,.65,2.42,.65),(-5.91,.92,2.97,.54),(-6.15,1,3.91,.44),(-5.83,1,4.91,.34),(-5.11,1,5.63,.19),(-4.61,1,5.94,.035)]
sweep('Caudal keel',curve,violet)
sweep('Caudal stripe',[(-2.38,0,2.14,.84,.62),(-3.54,.27,1.99,.805,.52),(-4.88,.65,2.05,.667,.48),(-6.22,.92,2.7,.49,.401),(-6.43,1,3.84,.345,.29)],lime)
for i in [1,2,3,4]:
 p=V(curve[i][:3]);t=(V(curve[i+1][:3])-V(curve[i-1][:3])).normalized()
 sweep('Tail scute',[(*(p+t*d),curve[i][3]*r) for d,r in [(-.55,.88),(-.34,1.128),(.21,1.124),(.29,1.043)]],violet if i%2 else '493492')
fin('Dorsal fluke',(-6,1,4.64),(-5.39,1,6.87),(-1.93,1,7.38),(-3.85,1,6.71),(-3.48,1,5.16),.15,teal,'50E990')
fin('Fluke lobe',(-5.66,1,4.94),(-5.3,1,5.76),(-3.48,1,5.16),(-4.41,1,5.6),(-5.68,1,4.64),.068,'039BAC','50E990')
fin('Caudal spur',(-4.7,.62,2.38),(-4.88,.62,1.97),(-5.33,.62,1.43),(-4.67,.62,1.58),(-4.12,.62,2.1),.09,teal)
for d,side in [(-1,'Left'),(1,'Right')]:
 for front in [True,False]:
  x,z,r=(1.12,3.43,1) if front else (-2.1,2.58,.85)
  x+=.48 if d==1 else 0
  y=d*1.05
  joint(('Arm' if front else 'Rear')+side,(x,y,z))
  elbow=x-.93
  wrist=x+(1.02 if front else -1.98)
  sweep('Upper limb',[(x,y,z+.45,.48),(x,y,z,.78*r),(x-.44,y*1.22,z-.65,.67*r),(elbow,y*1.41,1.65,.48),(elbow,y*1.41,1.45,.37)],violet)
  sweep('Forearm' if front else 'Hock',[(elbow,y*1.4,1.54,.43),(elbow+(.18 if front else -.15),y*1.56,1.62,.51*r),((elbow+wrist)/2,y*1.64,1.19,.45*r),(wrist,y*1.73,.41,.31),(wrist,y*1.73,.27,.27)],'493492')
  orb('Wrist',(wrist,y*1.73,.367),(.445,.567,.354),violet)
  for k in [-1,0,1]:
   a=wrist+.213-.133*abs(k);b1=y*1.73+k*.51
   sweep('Talon',[(a-.33,b1,.21,.16,.21),(a,b1,.32,.27,.35),(a+.32,b1+k*.136,.265,.231,.296),(a+.762,b1+k*.222,.14,.118,.144),(a+.823,b1+k*.299,.036,.025,.027)],blue if k!=d else '138DAE')
   sweep('Claw',[(a+.174,b1+k*.09,.455,.157,.122),(a+.414,b1+k*.16,.411,.174,.118),(a+.734,b1+k*.28,.235,.117,.098),(a+.964,b1+k*.38,.017,.014,.014)],'62CFDC' if k==d and front else '327FBA')
  if front:
   # Flared shoulder shield with a raised beveled insert.
   def shield(name,cx,cy,cz,w,h,depth,color):
    points=[(-1,-.57),(-.78,.45),(-.53,.84),(.64,1),(.99,.59),(.82,-.73),(.21,-.56),(-.5,-.74)]
    vs=[];fs=[]
    for n,(r,a) in enumerate([(.78,-1),(1,-.2),(.96,.72),(.82,.99)]):
     for i,(u,v) in enumerate(points):
      vs.append((cx+w*r*u,d*(cy+a*depth-.08*u*u),cz+h*r*v+.18*w*u))
      if n:
       k=n*8+i;l=n*8+(i+1)%8
       fs.append((k-8,l-8,l,k))
    fs.extend([list(reversed(range(8))),list(range(24,32))])
    if d<0:fs=[tuple(reversed(f)) for f in fs]
    o=obj(name,vs,fs,color)
    o.modifiers.new('Cast','SUBSURF').levels=2
   shield('Shoulder lining',x-.03,1.532,z+.28,.98,.604,.37,deep)
   shield('Pauldron',x,1.573,z+.36,.935,.58,.409,iris)
   shield('Inlay socket',x,1.977,z+.506,.39,.246,.089,violet)
   shield('Luminous inlay',x,2.04,z+.511,.318,.191,.075,acid)
   fin('Elbow blade',(wrist,y*2.14,.42),(x,y*2.33,2.12),(elbow-.52,y*2.15,2.32),(x-.79,y*2.37,.58),(x+.52,y*2.25,.44),.17,iris,'83E943')
  else:
   fin('Hock blade',(elbow+.23,y*1.41,1.99),(elbow+.59,y*1.41,1.66),(elbow+.91,y*1.41,.89),(elbow+.29,y*1.41,.92),(elbow-.05,y*1.41,1.41),.09,teal)


joint('Head',(2.43,0,3.61))
head=j
# Crown, orbital shelf, cheek, lip, gum and palate share one continuous surface.
# x, half width, crown, brow edge, cheek boundary, bite line, socket depth
stations=[
 (1.68,.94,4.28,4.08,3.41,3.11,0),
 (2.284,1.429,4.932,4.55,3.46,3.024,0),
 (2.962,1.562,5.146,4.79,3.475,3.055,0),
 (3.26,1.54,5.21,4.84,3.428,3.18,.035),
 (3.48,1.56,5.25,4.79,3.56,3.24,.25),
 (3.91,1.55,5.26,4.672,3.843,3.39,.39),
 (4.27,1.50,5.22,4.451,4.033,3.51,.325),
 (4.52,1.45,5.17,4.33,4.115,3.642,.103),
 (4.69,1.41,5.167,4.49,4.251,3.74,.015),
 (5.03,1.31,5.122,4.619,4.32,3.788,0),
 (5.47,1.16,5.044,4.59,4.31,3.828,0),
 (5.89,.883,4.929,4.488,4.26,3.793,0),
 (6.185,.57,4.823,4.396,4.19,3.753,0),
 (6.337,.273,4.758,4.327,4.156,3.681,0),
 (6.383,0,4.737,4.293,4.145,3.67,0)]
vs=[];fs=[];zones=[]
for i,(x,w,top,brow,cheek,lip,depth) in enumerate(stations):
 profile=[(0,top),(.48*w,top-.022),(.79*w,top-.115),
          (.95*w,min(top-.065,brow+.19)),(w+depth*.27,min(top-.099,brow+.115)),(w+depth*.27,brow+.01),
          (.998*w,brow-.033),(w-depth*1.25,brow-.061),
          (w-depth,(brow+cheek)*.5),(w-depth*.35,cheek+.061),
          (w,cheek),(.999*w,cheek-.082),(.972*w,lip+.128),
          (.941*w,lip+.025),(.882*w,lip),(.84*w,lip+.034),
          (.78*w,lip+.076),(.65*w,lip+.115),(.49*w,lip+.15),(0,lip+.196)]
 N=2*(len(profile)-1)
 # Wrap the entire lip around the nose and weld matching rows at the midline.
 roll=max(0,(x-5.47)/.913)
 offsets=[-.175,.023,.224,.346,.399,.425,.431,.428,.421,.4,.367,.337,.102,-.073,-.27,-.323,-.396,-.44,-.55,-.665]
 profile3=[(x+roll*offsets[k]*.85,y,z+roll*.048) for k,(y,z) in enumerate(profile)]
 vs.extend((u,-y,z) for u,y,z in profile3)
 vs.extend(profile3[-2:0:-1])
 if i:
  for k in range(N):
   u=i*N+k;v=i*N+(k+1)%N
   fs.append((u-N,v-N,v,u))
   l=min(k,N-1-k)
   zones.append(3 if l>=16 else 2 if l>=14 else 1 if l>=10 else 0)
fs.append(list(reversed(range(N))))
skull=obj('Orbital crown',vs,fs,violet)
for color in [lime,'762035','3A1021']:skull.data.materials.append(mat(color))
for poly,index in zip(skull.data.polygons,zones):poly.material_index=index
skull.modifiers.new('Continuous nose','WELD').merge_threshold=.0001
mod=skull.modifiers.new('Face contours','SUBSURF');mod.levels=mod.render_levels=4
# Dimple both nares directly into the smoothed bridge.
b.context.view_layer.objects.active=skull
b.ops.object.modifier_apply(modifier='Continuous nose')
b.ops.object.modifier_apply(modifier=mod.name)
skull.data.materials.append(mat(ink))
def slit(x,y,z):
 if abs(y)<1.15 or x>3.24 or x<2 or not 3.45<z<4.82:return 10
 return min(((x-2.94+i*.208-.122*t*t)/.048)**2+t*t
            for i in range(4) for t in [(z-4.18+i*.055)/.508])
shadows=skull.data.attributes.new('GillDepth','FLOAT','POINT')
for v in skull.data.vertices:
 x,y,z=v.co+head.location
 groove=slit(x,y,z)
 shadows.data[v.index].value=max(0,min(1,(1-groove)*1.8))
 if groove<2:
  v.co.y-=math.copysign(1,y)*(.093*math.exp(-groove*1.94)-.018*math.exp(-((groove-1)**2)*6))
 if abs(y)<.95 or x<4.7 or z<4.41:continue
 u=(x-5.169)/.164
 r=u*u+((z-4.491+.054*u)/.095)**2
 v.co.y-=math.copysign(.118*math.exp(-r*1.52)-.025*math.exp(-((r-1)**2)*2),y)
for face in skull.data.polygons:
 x,y,z=face.center+head.location
 u=(x-5.169)/.164
 if abs(y)>.95 and u*u+((z-4.491+.054*u)/.095)**2<.62:face.material_index=4
throat=orb('Throat',(3.79,0,3.28),(.708,1.057,.51),'461228')
def tooth(x,y,z,length,width=.236,angle=0):
 o=sweep('Blade tooth',[(x,y,z,.094,width),(x,y,z-length*.19,.102,width),(x-.031,y,z-length*.61,.073,width*.57),(x-.137,y,z-length,.004,.006)],ivory)
 if angle:
  from mathutils import Matrix
  center=V((x,y,z))-j.location
  for v in o.data.vertices:v.co=center+Matrix.Rotation(angle,3,'Z')@(v.co-center)
for d in [-1,1]:
 orb('Orbit',(3.958,d*1.23,4.448),(.54,.302,.405),'180F29').rotation_euler.y=.224
 orb('Iris',(4.007,d*1.47,4.369),(.26,.094,.245),'B6DE1F')
 orb('Pupil',(4.069,d*1.529,4.398),(.191,.056,.184),'1D1028')
 orb('Glint',(4.148,d*1.582,4.443),(.066,.025,.071),'FFFFFF')
 for x,y,z,h,w,a in [(3.96,1.232,3.55,.406,.18,0),(4.423,1.204,3.762,.488,.248,.08),(4.94,1.074,3.93,.571,.253,.22),(5.428,.91,3.931,.548,.243,.37),(5.763,.585,3.934,.533,.218,.75),(5.929,.228,3.885,.475,.199,1.37)]:
  tooth(x,y*d,z,h,w,-d*a)
joint('Jaw',(3.15,0,3.37))
jaw=j
sweep('Mandible',[(2.79,0,3.39,.74,.5),(3.16,0,3.16,1.13,.51),(4.32,0,3.15,1.215,.491),(5.41,0,3.358,.936,.479),(5.696,0,3.472,.632,.374),(5.827,0,3.564,.293,.259)],lime)
orb('Lower gum',(4.433,0,3.571),(1.253,1.015,.242),'651832').rotation_euler.y=-.117
orb('Tongue',(4.39,0,3.65),(.958,.854,.296),'DB364A')
for d in [-1,1]:
 sweep('Jaw hinge',[(2.68,d*1.25,3.59,.08),(3.1,d*1.277,3.35,.421),(3.64,d*1.132,3.01,.34),(4.21,d,2.97,.085)],'9AEA39')
 for x,y in [(4.214,1.035),(4.731,.94),(5.254,.71)]:tooth(x,d*y,3.474,-.441,.202)
drip=sweep('Venom',[(5.49,-.18,3.15,.17),(5.5,-.18,2.87,.063),(5.51,-.18,2.48,.046),(5.51,-.18,2.32,.165),(5.51,-.18,2.18,.072),(5.51,-.18,2.17,.014)],acid)
# Keep the falling drop vertical while its anchor follows the chin.
anchor=V((5.49,-.18,3.15))-jaw.location
for v in drip.data.vertices:v.co-=anchor
drip.location=anchor
head.rotation_euler.y=.005
driver=drip.driver_add('rotation_euler',1).driver
v=driver.variables.new();v.name='pitch';v.type='TRANSFORMS'
v.targets[0].id=jaw;v.targets[0].transform_type='ROT_Y';v.targets[0].transform_space='WORLD_SPACE'
driver.expression='-pitch'
jaw.parent=head
jaw.location-=head.location
for f,v in [(1,0),(10,0),(20,38),(27,36),(36,38),(54,38),(66,0)]:
 jaw.rotation_euler.y=math.radians(v)
 jaw.keyframe_insert('rotation_euler',frame=f)
 throat.scale.z=.51+v/43*.24
 throat.keyframe_insert('scale',index=2,frame=f)
sc.frame_end=66
sc.render.fps=30
for f,name in [(1,'Rest'),(10,'Chase'),(20,'Bite'),(54,'Recover')]:sc.timeline_markers.new(name,frame=f)
for o in sc.objects:
 if o.type=='MESH':
  for p in o.data.polygons:p.use_smooth=True
for h,m in mats.items():
 if h not in (violet,iris,deep,blue,teal,lime,'91CF43','493492','65E346','91DD14','50E990','83E943'):continue
 tree=m.node_tree;new=tree.nodes.new;link=tree.links.new
 shader=tree.nodes['Principled BSDF']
 tex=new('ShaderNodeTexCoord')
 # Deep countershading and a fine satin grain.
 sep=new('ShaderNodeSeparateXYZ');link(tex.outputs['Generated'],sep.inputs[0])
 ramp=new('ShaderNodeValToRGB')
 web=h in ('65E346','91DD14','50E990','83E943')
 for e,p,f in zip(ramp.color_ramp.elements,[.04,.97],[.43,1.21]):
  e.position=p;e.color=(*[c*f for c in m.diffuse_color[:3]],1)
 if web:
  ramp.color_ramp.elements[0].color=(.005,.32,.24,1)
  ramp.color_ramp.elements.new(.63).color=(*m.diffuse_color[:3],1)
 link(sep.outputs['Z'],ramp.inputs[0])
 color=ramp.outputs[0]
 if h==violet:
  attr=new('ShaderNodeAttribute');attr.attribute_name='GillDepth'
  shading=new('ShaderNodeMixRGB');shading.inputs[2].default_value=(.009,.003,.023,1)
  link(attr.outputs['Fac'],shading.inputs[0]);link(color,shading.inputs[1]);color=shading.outputs[0]
 link(color,shader.inputs['Base Color'])
 grain=new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=130;grain.inputs['Detail'].default_value=2
 link(tex.outputs['Object'],grain.inputs[0])
 bump=new('ShaderNodeBump');bump.inputs['Strength'].default_value=.115;bump.inputs['Distance'].default_value=.0016
 link(grain.outputs[0],bump.inputs['Height']);link(bump.outputs[0],shader.inputs['Normal'])
 shader.inputs['Roughness'].default_value=.43
 shader.inputs['Coat Weight'].default_value=.12
 shader.inputs['Coat Roughness'].default_value=.31

orbground=mat('F6F8FF')
b.ops.mesh.primitive_plane_add(size=600);b.context.object.data.materials.append(orbground)
sc.world=b.data.worlds.new('Studio');sc.world.color=(.38,.43,.56)

def aim(o,p):o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size,color in [((-5,-6,10),1050,5,(1,.88,.8)),((4,-4,7),750,4,(.92,.89,1)),((1,4,8),960,5,(.76,.88,1)),((-6,3,5),470,3,(.38,.86,1))]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,2))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
def view(pos,target,w):
 cam.location=pos;aim(cam,target);cam.data.ortho_scale=w
view((17,-32,6.42),(0,0,3.69),13.85)
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.render.resolution_x=840;sc.render.resolution_y=600;sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.88
def render(n,f):
 sc.frame_set(f);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

for o in sc.objects:
 if o.parent:continue
 o.location*=3
 if o.type=='LIGHT':
  o.data.energy*=9;o.data.size*=3
 elif o==cam:cam.data.ortho_scale*=3;cam.data.clip_end=20000
 else:o.scale*=3
for m in mats.values():
 for n in m.node_tree.nodes:
  if n.type=='BUMP':n.inputs['Distance'].default_value*=3
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA'
  space.overlay.show_overlays=False;space.shading.type='MATERIAL'
sc.frame_set(1)
b.context.view_layer.update()
graph=b.context.evaluated_depsgraph_get()
for limb in [o for o in root.children if o.name.startswith(('Arm','Rear'))]:
 for toe in [o for o in limb.children if o.name.startswith('Talon')]:
  toe.location.z-=min(v.co.z for v in toe.evaluated_get(graph).data.vertices)+limb.location.z+toe.location.z
b.ops.object.select_all(action='DESELECT')
jaw.select_set(True)
b.context.view_layer.objects.active=jaw
sc.render.filepath='//AbyssPreview.png'
sc.render.resolution_x=1560;sc.render.resolution_y=1080
sc.render.resolution_percentage=int(sys.argv[1]) if len(sys.argv)>1 else 100
sc.cycles.samples=9 if sc.render.resolution_percentage==100 else 3
b.context.preferences.filepaths.save_version=0
path=str(out/'AbyssDrake.blend')
b.ops.wm.save_as_mainfile(filepath=path,compress=True)
b.ops.wm.open_mainfile(filepath=path)
sc=b.context.scene
jaw=b.data.objects['Jaw']
assert jaw.parent.name=='Head'
for f,a in [(1,0),(20,38),(66,0)]:
 sc.frame_set(f)
 assert abs(math.degrees(jaw.rotation_euler.y)-a)<.001
graph=b.context.evaluated_depsgraph_get()
meshes=[o.evaluated_get(graph) for o in b.data.objects['Abyss Drake'].children_recursive if o.type=='MESH']
toes=[min((o.matrix_world@v.co).z for v in o.data.vertices) for o in meshes if o.name.startswith('Talon')]
assert len(toes)==12 and max(map(abs,toes))<.001,toes
print('tris',sum(len(m.data.loop_triangles) for m in meshes),flush=True)
for frame in range(1,67):
 sc.frame_set(frame)
 assert abs(b.data.objects['Venom'].matrix_world.to_euler().y)<.001
 assert 0<=jaw.rotation_euler.y<=math.radians(43.01)
 assert (jaw.matrix_world.translation-jaw.parent.matrix_world@jaw.location).length<.0001
cam=sc.camera
pos=cam.location.copy();angle=cam.rotation_euler.copy();width=cam.data.ortho_scale
if 'check' in sys.argv:
 sc.render.resolution_x=720;sc.render.resolution_y=650
 for label,pos in [('Front',(67,0,12)),('Profile',(12,-60,12)),('Angle',(57,-42,14))]:
  view(pos,(12,0,10.7),18)
  for f in [1,20]:
   sc.frame_set(f);sc.render.filepath=str(Path(tempfile.gettempdir())/('Drake'+label+str(f)+'.png'));b.ops.render.render(write_still=True)
 raise SystemExit
view((43,-56,12),(12,0,10.58),18.5)
sc.render.resolution_x=980;sc.render.resolution_y=880
render('AbyssFace',20)
view((65,0,12),(12,0,10.55),19)
render('AbyssFront',1)
cam.location=pos;cam.rotation_euler=angle;cam.data.ortho_scale=width
sc.render.resolution_x=1560;sc.render.resolution_y=1080
render('AbyssChase',20)
render('AbyssRest',1)
