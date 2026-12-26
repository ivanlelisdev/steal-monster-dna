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
fire=['C73309','F35303','FF8102','FFAB03','FFCD08','FFE335']
dark='311D38'; hide='50263F';plate='653453';rim='854466';ink='1B1023';belly='F2AF65';ivory='FFF2C9';gold='FFAA11'
def empty(name,loc,parent=None):
 o=b.data.objects.new(name,None);sc.collection.objects.link(o);o.parent=parent;o.location=loc;o.empty_display_size=.16
 return o
root=empty('Magma Dragon',(0,0,0));root['species']=34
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
 N=max(N,12);vs=[];fs=[];ps=[V(k[:3]) for k in path];a=V(axis)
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
def orb(n,p,r,h,sub=2):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=sub);o=b.context.object;o.name=n;o.parent=j;o.location=V(p)-j.location;o.scale=r;o.data.materials.append(mat(h));return o
def spike(p,q,r,h=fire[2],bend=.07,n='Cinder'):
 a=V(p);d=V(q)-a
 return tube(n,[(*a,r),(*(a+d*.42+V((0,0,bend))),r*.72),(*q,.009)],h,6,.009,(0,1,0) if abs(d.x)>abs(d.y) else (1,0,0))
def gem(p,r,h,angle=0):
 b.ops.mesh.primitive_cube_add();o=b.context.object;o.parent=j;o.location=V(p)-j.location;o.name='Ember inlay';o.rotation_euler.y=angle
 for v in o.data.vertices:v.co=V([v.co[i]*r[i] for i in range(3)])
 o.data.materials.append(mat(h));m=o.modifiers.new('Cut facets','BEVEL');m.width=min(r)*.6;m.segments=1
joint('Body',(0,0,1.86))
tube('Rib cage',[(0,1.94,1.54,.38),(0,1.48,1.65,.69,.66),(0,.52,1.81,.78,.74),(0,-.37,1.98,1.02,.99),(0,-.98,2.24,.89,.83),(0,-1.21,2.54,.64)],hide,10,.06)
tube('Arch',[(0,-.74,2.14,.9),(0,-1.08,2.62,.72),(0,-1.18,3.18,.55),(0,-1.4,3.84,.46),(0,-1.84,4.35,.47),(0,-2.02,4.53,.51)],plate,10)
for i,(y,z,r,dy,dz) in enumerate([(1,1.19,.44,-.56,-.12),(.47,1.08,.53,-.54,-.04),(-.05,1.05,.64,-.58,.09),(-.60,1.14,.72,-.51,.25),(-1.07,1.38,.74,-.41,.4),(-1.46,1.76,.69,-.26,.51),(-1.7,2.24,.59,-.04,.52),(-1.72,2.73,.48,.01,.45),(-1.71,3.15,.4,-.07,.42),(-1.78,3.54,.35,-.18,.4),(-1.95,3.92,.32,-.29,.38)]):
 tube('Throat scute',[(0,y,z,r,.18),(0,y+dy*.72,z+dz*.72,r*.96,.26),(0,y+dy,z+dz,r*.83,.16)],belly if i%2==0 else 'FFCA81',8,.025)
for y,z,r in [(-1.22,4.38,.24),(-.90,4.02,.25),(-.78,3.6,.24),(-.6,3.19,.21),(.6,2.43,.2),(1.15,2.23,.19)]:
 spike((0,y,z),(0,y+.85,z+.28),r,fire[3],.13)
joint('Tail',(0,1.53,1.6))
path=[(0,1.44,1.64,.58),(-.52,2.05,1.43,.52),(-1.35,2.7,1.04,.44),(-2,3.38,.62,.38),(-2.12,4.07,.315,.31),(-1.68,4.61,.26,.26),(-.6,4.85,.22,.22),(.85,4.6,.34,.2),(2.35,4.12,.42,.165),(3.65,3.53,.62,.15),(4.58,2.75,.76,.12),(5.12,1.87,.57,.08),(5.13,1.4,.31,.01)]
tube('Whip',path,dark,10,.02,(0,0,1))
for i,(a,c) in enumerate(zip(path,path[1:])):
 d=V(c[:3])-V(a[:3]);p=V(a[:3]);r=a[3]
 tube('Tail plate',[(*p,r*1.13),(*(p+d*.8),r*1.05),(*c[:3],c[3])],plate if i%2 else hide,8,.02,(0,0,1))
 spike(p+V((0,0,r*.8)),p+d.normalized()*(r+.18)+V((0,0,r*1.8+.1)),r*.42,fire[2+i%2])
 tube('Lava seam',[(*(p+V((0,0,r*.6))),r*.95,r*.22),(*(V(c[:3])+V((0,0,c[3]*.6))),c[3]*.95,c[3]*.22)],fire[2],6,.006,(0,0,1))
for s,side in [(-1,'Left'),(1,'Right')]:
 for rear in [True,False]:
  if rear:
   hip=(s*.56,1.15,1.66);knee=(s*1.07,.87,1.12);ankle=(s*1.35,1.66,.39);foot=V((s*1.41,1.42,.25))
  else:
   hip=(s*.79,-.68,2.36);knee=(s*1.68,-.32,1.56);ankle=(s*2.36,-1.23,.44);foot=V((s*2.51,-1.46,.26))
  joint(('Rear' if rear else 'Arm')+side,hip)
  a=V(hip);d=V(knee);e=V(ankle)
  tube('Haunch' if rear else 'Bicep',[(*a,.52),(*a.lerp(d,.53),.64),(*d,.38)],hide,9,.055,(0,1,0))
  tube('Greave',[(*d,.37),(*d.lerp(e,.3),.52),(*d.lerp(e,.74),.38),(*e,.28)],dark,8,.04)
  orb('Heel',e,(.37,.4,.38),dark)
  if not rear:
   tube('Pauldron',[(*a.lerp(d,-.14),.53),(*a.lerp(d,.23),.75),(*a.lerp(d,.57),.73),(*a.lerp(d,.65),.58)],plate,8,.065,(0,1,0))
   for k in range(2):
    gem((s*(.9+.39*k),-1.225+.13*k,2.59-.22*k),(.14,.075,.14),fire[3],s*.48)
   spike((s*1.8,-.25,1.68),(s*2.26,.05,2.02),.17,plate)
   for f in [.32,.61]:
    p=d.lerp(e,f)+V((s*.3,-.29,.1))
    gem(p,(.09,.065,.16),fire[2],-s*.5)
  # Build each foot along its own outward bearing with a flat weight-bearing sole.
  size=.84 if rear else 1
  def pad(name,rows,color):
   vs=[];fs=[]
   for i,(x,y,lo,hi,width) in enumerate(rows):
    for l in range(16):
     w=2*pi*l/16
     xx=x+width*cos(w)
     z=lo+(hi-lo)*((1+sin(w))*.5)**1.42
     vs.append((foot.x+s*size*(xx+.23*y),foot.y+size*(.23*xx-y),z*size))
     if i:
      q=i*16+l;r=i*16+(l+1)%16
      fs.append((q-16,r-16,r,q))
   fs.extend([list(reversed(range(16))),list(range(len(vs)-16,len(vs)))])
   obj(name,vs,fs,color)
  pad('Instep',[(0,-.58,.035,.47,.25),(0,-.38,0,.78,.46),(0,-.12,0,.69,.62),(0,.18,0,.47,.71),(0,.45,.06,.33,.47)],dark)
  pad('Ankle shield',[(0,-.29,.48,.85,.29),(0,-.06,.43,.8,.47),(0,.14,.4,.68,.44),(0,.38,.37,.51,.16)],plate)
  for k in [-1,0,1]:
   def row(y,lo,hi,w):
    return (k*(.34+.22*y),y-abs(k)*.14,lo,hi*(1-.12*abs(k)),w*(1-.1*abs(k)))
   pad('Knuckle',[row(*r) for r in [(-.09,.045,.4,.18),(.18,0,.62,.28),(.32,0,.6,.28),(.46,0,.41,.23),(.58,0,.49,.26),(.71,0,.38,.22),(.76,.04,.27,.15)]],hide)
   pad('Claw socket',[row(*r) for r in [(.48,.14,.41,.18),(.59,.08,.49,.244),(.69,.065,.415,.23),(.76,.06,.345,.19)]],rim)
   pad('Hooked talon',[row(*r) for r in [(.65,.065,.35,.16),(.755,.065,.384,.176),(.87,.086,.34,.144),(1,.066,.22,.096),(1.12,.013,.062,.024),(1.14,.006,.015,.006)]],fire[3])
  spike((foot.x+s*.33,foot.y+.2,.41),(foot.x+s*.6,foot.y+.52,.22),.116,fire[2],.04,'Heel spur')
 joint('Wing'+side,(s*.6,.06,2.52))
 def P(x,y,z):return V((s*x,y,z))
 shoulder=P(.6,.06,2.52)
 elbow=P(1.97,.86,3.16)
 wrist=P(3.04,-.29,5.75)
 flank=P(.65,1.12,1.51)
 tube('Wing humerus',[(*shoulder,.39),(*P(1.03,.29,2.86),.38),(*P(1.67,.71,3.04),.25),(*elbow,.215)],hide,12,.02,(0,1,0))
 orb('Elbow',elbow,(.242,.244,.26),dark)
 spike(elbow,elbow+P(.41,.51,.35),.16,plate,.06)
 tips=[flank,P(2.48,1.59,1.87),P(4.36,1.38,1.72),P(6.01,1.05,2.45),P(7.16,.78,3.3)]
 joints=[elbow,P(2.99,.47,3.94),P(4.01,.25,4.02),P(5.17,.18,4.58),P(5.49,.04,5.27)]
 def rib(i,t):
  a=joints[i];end=tips[i]
  if t<=.5:
   u=2*t
   return wrist.lerp(a,u)+P(.075 if i else -.09,-.07,.08)*4*u*(1-u)
  u=2*t-1
  return a.lerp(end,u)+P([-.06,.04,.13,.15,.22][i],.08,.1)*4*u*(1-u)
 # Web the elbow to the rib cage along the trailing edge of the upper arm.
 vs=[];fs=[]
 for k in range(7):
  t=k/6
  vs.extend([rib(0,.5+t*.5),shoulder.lerp(flank,t)])
  if k:fs.append((2*k-2,2*k-1,2*k+1,2*k))
 o=obj('Axillary web',vs,fs,fire[0]);o.modifiers.new('Web','SOLIDIFY').thickness=.035
 for i in range(4):
  vs=[wrist];fs=[];bands=[]
  for row in range(1,13):
   t=row/12
   for l in range(9):
    u=l/8;bulge=4*u*(1-u)
    vs.append(rib(i,t).lerp(rib(i+1,t),u)+V((0,.21*bulge*sin(pi*t),(.8 if i!=3 else .53)*bulge*t**4)))
    if l:
     q=len(vs)-1
     fs.append((0,q-1,q) if row==1 else (q-10,q-1,q,q-9));bands.append(min(5,max(0,int(5.9*t**1.65-.45+.47*bulge))))
  o=obj('Sunfire sail',vs,fs,fire[0])
  for h in fire[1:]:o.data.materials.append(mat(h))
  for face,k in zip(o.data.polygons,bands):face.material_index=k
  o.modifiers.new('Wing skin','SOLIDIFY').thickness=.032
 tube('Flank tendon',[(*rib(0,k/12),.067) for k in range(6,13)],hide,12,.008,(0,1,0))
 tube('Wing forearm',[(*rib(0,k/12),.17+.055*k/6) for k in range(7)],dark,12,.015,(0,1,0))
 for i in range(1,5):
  r=.153 if i==4 else .108
  tube('Wing finger',[(*rib(i,k/12),r*(1-k/12)**.72+.012) for k in range(13)],plate if i==4 else dark,12,.009,(0,1,0))
  orb('Carpal ridge',joints[i],(r*.79,r*.79,r*.86),plate)
  spike(tips[i].lerp(joints[i],.05),tips[i]+P(.022,.02,-.084),.036,ink,.008)
 orb('Wing joint',wrist,(.275,.26,.25),plate)
 tube('Wing thumb',[(*wrist,.16),(*(wrist+P(-.21,-.14,.14)),.138),(*(wrist+P(-.39,-.24,.13)),.091),(*(wrist+P(-.62,-.31,-.045)),.007)],fire[2],12,.008,(0,1,0))
joint('Head',(0,-1.82,4.44));head=j
tube('Skull',[(0,-1.46,4.6,.35,.34),(0,-1.85,4.73,.57,.53),(0,-2.26,4.78,.49,.44),(0,-2.49,4.77,.33,.26)],dark,10)
tube('Muzzle',[(0,-2.16,4.71,.4,.25),(0,-2.72,4.77,.34,.17),(0,-3.11,4.85,.32,.2),(0,-3.21,4.83,.23,.13)],plate,8)
tube('Palate',[(0,-2.05,4.5,.36,.1),(0,-2.76,4.62,.31,.092),(0,-3.13,4.68,.24,.08)],'701730')
for s in [-1,1]:
 for k in range(3):
  y=-1.88+k*.16;z=4.84-k*.2
  spike((s*.4,y,z),(s*.56,y+.82,z-.21),.22,plate if k!=1 else dark,.05)
 for y,z,l in [(-2,5.05,1.25),(-1.72,4.85,1.34),(-1.52,4.64,1.17)]:
  spike((s*.25,y,z),(s*.53,y+l,z+.29),.19,fire[2],-.045)
 spike((s*.09,-2,5.12),(s*.17,-1.06,5.59),.16,fire[3],-.04)
 tube('Zygoma',[(s*.27,-2.57,4.69,.115),(s*.46,-2.25,4.63,.14),(s*.51,-1.65,4.56,.22)],rim,6)
 orb('Eye socket',(s*.447,-2.278,4.885),(.12,.287,.16),ink)
 orb('Iris',(s*.54,-2.352,4.88),(.061,.16,.093),fire[5])
 orb('Pupil',(s*.587,-2.406,4.89),(.024,.032,.082),ink)
 orb('Glint',(s*.605,-2.433,4.922),(.016,.019,.019),ivory,1)
 tube('Brow',[(s*.33,-2.65,4.87,.052),(s*.52,-2.32,4.99,.121),(s*.48,-1.91,5.163,.139),(s*.44,-1.58,5.15,.022)],plate,6)
 orb('Nostril',(s*.291,-3.046,4.92),(.039,.085,.046),ink)
 for i in range(5):
  y=-2.4-.167*i; z=4.56+i*.029
  spike((s*(.32-.018*i),y,z),(s*(.32-.018*i),y+.035,z-(.198 if i==3 else .125)),.069,ivory,0,'Upper fang')
joint('Jaw',(0,-2.045,4.46))
jaw=j
# Author the muzzle in world coordinates, then rebase on the hinge.

tube('Mandible',[(0,-1.94,4.4,.36,.19),(0,-2.29,4.34,.379,.17),(0,-2.76,4.42,.31,.126),(0,-3.083,4.515,.245,.106)],belly,8)
tube('Gums',[(0,-2.08,4.46,.34,.08),(0,-2.56,4.49,.29,.084),(0,-3.03,4.57,.22,.061)],'961D26',8)
tube('Tongue',[(0,-2.07,4.46,.21,.09),(0,-2.39,4.53,.22,.089),(0,-2.81,4.55,.158,.045)],'F54838',8)
for s in [-1,1]:
 for i in range(4):
  y=-2.48-.16*i;z=4.48+.025*i
  spike((s*(.252-.02*i),y,z),(s*(.249-.02*i),y+.019,z+.124),.053,ivory,0,'Lower fang')
jaw.parent=head;jaw.location-=head.location
jaw.rotation_mode='XYZ'
for f,angle in [(1,0),(17,0),(23,23),(29,48),(34,43),(54,43),(64,0)]:
 jaw.rotation_euler.x=math.radians(angle);jaw.keyframe_insert('rotation_euler',index=0,frame=f)
jaw.animation_data.action.name='Chase | Jaw roar'
for f,n in [(1,'Rest'),(17,'Chase begins'),(34,'Roar'),(64,'Rest')]:sc.timeline_markers.new(n,frame=f)
sc.frame_end=64;sc.render.fps=30
sc.frame_set(1)
sc.world=b.data.worlds.new('Studio');sc.world.color=(.47,.48,.62)
b.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.022));floor=b.context.object;floor.name='Backdrop';floor.data.materials.append(mat('F6F8FF'))
def aim(o,p):o.rotation_euler=(V(p)-o.location).to_track_quat('-Z','Y').to_euler()
for loc,power,size,color in [((-5,-6,10),1050,5,(1,.88,.8)),((4,-4,7),750,4,(.92,.89,1)),((1,4,8),1450,4,(1,.73,.62))]:
 b.ops.object.light_add(type='AREA',location=loc);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,2))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
def view(pos,target,w):
 cam.location=pos;aim(cam,target);cam.data.ortho_scale=w
view((-10,-21,5.42),(-.33,0,2.89),14.45)
sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.render.resolution_x=900;sc.render.resolution_y=540;sc.render.resolution_percentage=100
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-.88
def render(n,f):
 sc.frame_set(f);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)
b.ops.object.select_all(action='DESELECT')
for o in root.children_recursive:
 if o.type!='MESH':continue
 for face in o.data.polygons:face.use_smooth=True
 if o.name.startswith(("Sunfire sail","Axillary web")):
  if 'Molten silk' not in b.data.materials:
   m=mat('F35303').copy();m.name='Molten silk'
   tree=m.node_tree;p=tree.nodes['Principled BSDF'];p.inputs['Roughness'].default_value=.6
   attr=tree.nodes.new('ShaderNodeVertexColor');attr.layer_name='Flame'
   for slot in ['Base Color','Emission Color']:tree.links.new(attr.outputs[0],p.inputs[slot])
  o.data.materials.clear();o.data.materials.append(b.data.materials['Molten silk'])
  attr=o.data.color_attributes.new(name='Flame',type='FLOAT_COLOR',domain='POINT')
  for i,v in enumerate(attr.data):
   t=((i-1)//9+1)/12 if i else 0
   u=((i-1)%9)/8
   if o.name.startswith("Axillary"):t=.5+.5*(i//2)/6;u=0
   k=5*(t**1.36)*(.91+.09*sin(pi*u));a=int(k)
   v.color=tuple(x+(y-x)*(k-a) for x,y in zip(mat(fire[a]).diffuse_color,mat(fire[min(5,a+1)]).diffuse_color))
  o.modifiers.new('Silk','SUBSURF').levels=2
 elif o.name.startswith('Ember inlay'):
  o.modifiers[0].segments=4
  o.modifiers.new('Normals','WEIGHTED_NORMAL')
 else:
  mod=o.modifiers.new('Polish','SUBSURF');mod.levels=2;mod.render_levels=2
def surface(m,wing=False,scute=False):
 tree=m.node_tree
 def node(name,x,y):
  n=tree.nodes.new('ShaderNode'+name);n.location=(x,y);return n
 def wire(src,n,s):tree.links.new(src,n.inputs[s])
 p=tree.nodes['Principled BSDF']
 coord=node('TexCoord',-1300,100).outputs['Object']
 noise=node('TexNoise',-1060,-310);wire(coord,noise,0);noise.inputs['Scale'].default_value=3.2;noise.inputs['Detail'].default_value=4
 cells=node('TexVoronoi',-1060,130);cells.feature='DISTANCE_TO_EDGE';cells.inputs['Scale'].default_value=3 if wing else 6.4
 wire(coord,cells,'Vector')
 ramp=node('ValToRGB',-800,160);wire(cells.outputs['Distance'],ramp,0)
 r=ramp.color_ramp;r.elements[0].position=.008;r.elements[1].position=.13
 r.elements[0].color=(.48,.17,.1,1) if wing else (.14,.08,.17,1)
 mix=node('MixRGB',-470,260);mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.26 if scute else .47 if wing else .88
 base=p.inputs['Base Color']
 if wing:wire(base.links[0].from_socket,mix,1)
 else:mix.inputs[1].default_value=m.diffuse_color
 wire(ramp.outputs[0],mix,2)
 tone=node('ValToRGB',-790,-300);wire(noise.outputs[0],tone,0)
 r=tone.color_ramp;r.elements[0].position=.29;r.elements[0].color=(.43,.19,.15,1);r.elements[1].position=.66
 tint=node('MixRGB',-245,260);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.76
 wire(mix.outputs[0],tint,1);wire(tone.outputs[0],tint,2);wire(tint.outputs[0],p,'Base Color')
 if wing:wire(tint.outputs[0],p,'Emission Color')
 bump=node('Bump',-240,-230);bump.inputs['Strength'].default_value=.28;bump.inputs['Distance'].default_value=.008 if wing or scute else .026
 wire(ramp.outputs[0],bump,'Height');wire(bump.outputs[0],p,'Normal')
 if not wing and not scute:
  mask=node('MapRange',-500,-520);wire(noise.outputs[0],mask,0);mask.inputs[1].default_value=.56;mask.inputs[2].default_value=.71
  seam=node('Math',-500,-75);seam.operation='LESS_THAN';wire(cells.outputs['Distance'],seam,0);seam.inputs[1].default_value=.029
  glow=node('Math',-240,-560);glow.operation='MULTIPLY';wire(seam.outputs[0],glow,0);wire(mask.outputs[0],glow,1)
  p.inputs['Emission Color'].default_value=(3,.26,.009,1);wire(glow.outputs[0],p,'Emission Strength')
for h in (dark,hide,plate,rim,belly,"FFCA81"):
 if h in mats:surface(mats[h],scute=h in (belly,"FFCA81"))
surface(b.data.materials['Molten silk'],wing=True)
# Sixfold boss scale. Keep light falloff and framing consistent.
for o in sc.objects:
 if o.parent:continue
 o.location*=6
 if o.type=='LIGHT':
  o.data.energy*=36
  o.data.size*=6
 elif o==cam:cam.data.ortho_scale*=6
 else:o.scale*=6
for m in b.data.materials:
 if m.use_nodes:
  for n in m.node_tree.nodes:
   if n.type=='BUMP':n.inputs['Distance'].default_value*=6
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active
  space.region_3d.view_perspective='CAMERA'
  space.overlay.show_overlays=False
  space.shading.type='MATERIAL'
sc.render.resolution_x=1300
sc.render.resolution_y=780
sc.cycles.samples=6
sc.render.filepath='//MagmaDragon.png'
b.context.preferences.filepaths.save_version=0
path=str(out/'MagmaDragon.blend')
b.ops.wm.save_as_mainfile(filepath=path,compress=True)
b.ops.wm.open_mainfile(filepath=path)
sc=b.context.scene
root=b.data.objects['Magma Dragon']
jaw=b.data.objects['Jaw']
assert jaw.parent.name=='Head' and len(jaw.children)>=11
for f,angle in [(1,0),(34,43),(64,0)]:
 sc.frame_set(f)
 assert abs(math.degrees(jaw.rotation_euler.x)-angle)<.001
sc.frame_set(1)
dg=b.context.evaluated_depsgraph_get()
meshes=[o.evaluated_get(dg) for o in root.children_recursive if o.type=='MESH']
assert all(o.data.materials for o in meshes)
pts=[o.matrix_world@V(v) for o in meshes for v in o.bound_box]
print('Bounds', [round(max(a)-min(a),2) for a in zip(*pts)],'tris',sum(len(o.data.loop_triangles) for o in meshes),flush=True)
cam=sc.camera
pose=cam.matrix_world.copy()
width=cam.data.ortho_scale
view((-32,-46,12),(-15,-11,2.9),16)
sc.render.resolution_percentage=50
render('FootStudy',1)
view((49,92,44),(0,0,17),90)
render('WingBack',1)
cam.matrix_world=pose
cam.data.ortho_scale=width
sc.render.resolution_percentage=100
render('Textured',1)
render('Roar',34)
