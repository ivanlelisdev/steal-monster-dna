import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.132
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
  bump=add('ShaderNodeBump');bump.location=(-230,-160);bump.inputs['Strength'].default_value=.175;bump.inputs['Distance'].default_value= .0012 if r>.5 else .0018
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

navy=paint('Midnight coverts','243465')
blue=paint('Flight indigo','374F9B')
cap=paint('Cornflower crest','5269BC')
shadow=paint('Ink','151D41')
cream=paint('Porcelain plumage','FFF1E0')
pearl=paint('Pearl shadows','EBD4C3')
red=paint('Cardinal','E73146')
wine=paint('Burgundy','A91C39')
sky=paint('Azure','147AD4')
gold=paint('Saffron keratin','FFAD29',.39)
amber=paint('Mandarin','EB6C13',.4)
inner=paint('Gape','4D0D21',.45)
tongue=paint('Tongue','F25865',.4)
talon=paint('Graphite','423544',.42)
iris=paint('Steel iris','506094',.22)
pupil=paint('Onyx','0D1022',.18)
white=paint('Glint','FFFFFF',.18,.7)
root=bone('Root',(0,0,0),(0,0,.6))
sp=bone('Spine',(-.99,0,2.38),(.08,0,3.05),root)
ch=bone('Breast',(.08,0,3.05),(.52,0,3.68),sp)
neck=bone('Neck',(.52,0,3.68),(.67,0,4),ch)
head=bone('Head',(.67,0,4),(1.32,0,4.34),neck)
jaw=bone('Jaw',(1.12,0,4.26),(1.86,0,4.25),head)
tail=bone('Tail',(-.77,0,2.52),(-1.6,0,2.06),sp)
# Oblique breast cross sections. The ivory underside meets the jacket at the same edge loop.
sections=[(-1.25,2.19,.14,.17),(-1.08,2.3,.316,.31),(-.75,2.5,.478,.483),(-.29,2.81,.624,.677),(.12,3.086,.713,.766),(.43,3.38,.674,.675),(.61,3.62,.538,.49),(.7,3.85,.424,.411)]
o=loft('Keel and mantle',[[(x-.61*v*d,r*u,z+.8*v*d) for u,v in ring(16,.94)]for x,z,r,d in sections],navy,[sp,sp,sp,blend(sp,ch,.28),blend(sp,ch,.77),ch,ch,blend(ch,neck,.5)],.053)
o.data.materials.append(cream)
for p in o.data.polygons:
 x,y,z=p.center/S
 if p.index>=2 and (p.index-2)%16 in (8,9,10,11,12,13,14) and p.index>=18:p.material_index=1
profile('Gorget',red,[ch,ch,neck,head],[(.935,0,3.339,.086,.096),(.866,0,3.637,.358,.426),(.754,0,3.92,.494,.525),(.776,0,4.105,.468,.578)],True)
profile('Crown',blue,head,[(.71,0,3.77,.352,.349),(.704,0,3.92,.554,.506),(.694,0,4.168,.694,.624),(.705,0,4.46,.695,.642),(.669,0,4.715,.638,.608),(.62,0,4.863,.471,.487),(.59,0,4.944,.227,.269)],True,ring(16,.93),.064)
def sweep(n,m,w,seq,axis=(0,1,0),N=10,be=.024):
 pts=[V(q[:3]) for q in seq];rows=[];a=V(axis)
 for i,(_,_,_,r,d) in enumerate(seq):
  t=(pts[min(len(seq)-1,i+1)]-pts[max(0,i-1)]).normalized()
  u=t.cross(a).normalized();a=u.cross(t).normalized()
  rows.append([pts[i]+a*(r*x)+u*(d*y) for x,y in ring(N)])
 return loft(n,rows,m,[w]*len(seq) if isinstance(w,str) else w,be)
for k in [-1,1]:
 side='.R' if k<0 else '.L'
 # Occipital feathers with scarlet tips
 for i,(z,h,l) in enumerate([(4.63,4.932,-.875),(4.26,4.018,-.49)]):
  o=sweep('Pennant'+side,blue if not i else wine,head,[(.69,k*.35,z-.01,.264,.17),(.275,k*.393,z,.262,.176),(-.111,k*.367,(z+h)/2,.183,.142),(l,k*.349,h,.026,.022)])
  o.data.materials.append(red)
  for p in o.data.polygons:
   if p.center.x/S<-.226:p.material_index=1
 # Frontal mask and inlaid eye
 normal=V((.65,k*.76,.05)).normalized();u=V((.76,-k*.65,0));v=V((0,0,1))
 origin=V((1.091,k*.49,4.374))
 def disk(name,m,x,z,rx,rz,depth,relief):
  center=origin+u*x+v*z
  loft(name+side,[[center+u*(a*rx*f)+v*(b1*rz*f)+normal*(depth+d) for a,b1 in ring(24,1)]for f,d in [(.76,-.135),(1,-.04),(.94,0),(.69,relief),(.27,relief*1.33)]],m,[head]*5,.009)
 disk('Orbit',shadow,0,0,.314,.335,.009,.014)
 disk('Ivory ring',cream,-.003,-.014,.277,.299,.027,.014)
 disk('Iris',iris,.032,.041,.257,.264,.052,.017)
 disk('Pupil',pupil,.057,.059,.218,.231,.071,.019)
 disk('Star',white,-.03,.184,.067,.072,.112,.009)
 disk('Pin light',white,.126,-.023,.022,.025,.114,.005)
 sweep('Ruby cheek'+side,red,head,[(.623,k*.513,4.188,.051,.059),(.777,k*.565,4.082,.108,.156),(1.021,k*.467,3.994,.122,.168),(1.214,k*.205,3.958,.125,.159),(1.211,k*.008,3.942,.104,.107)],be=.018)
 sweep('Silk brow'+side,blue,head,[(.211,k*.398,4.749,.082,.054),(.61,k*.467,4.746,.148,.103),(.953,k*.424,4.751,.17,.093),(1.278,k*.279,4.628,.09,.04)],be=.019)
 # Split wing fan. Z profiles keep the overlap readable from both sides.
 arm=bone('Wing'+side,(.14,k*.414,3.32),(-.06,k*1.109,3.39),ch)
 wrist=bone('Wrist'+side,(-.06,k*1.109,3.39),(.188,k*1.91,4.232),arm)
 tip=bone('Primaries'+side,(.188,k*1.91,4.232),(-.68,k*4.4,5.5),wrist)
 def panel(name,m,w,seq,be=.034):
  return loft(name+side,[[(x+d*i,k*y,z+r*j) for i,j in ring(8,.62)] for x,y,z,d,r in seq],m,[w]*len(seq) if isinstance(w,str) else w,be)
 for i,(y,z,h,x) in enumerate([(4.183,4.977,.435,-.689),(3.86,4.303,.46,-.71),(3.25,3.532,.433,-.666),(2.53,3.048,.394,-.535),(1.84,2.795,.326,-.515),(1.26,2.689,.261,-.47)]):
  yy=[1.64,1.48,1.21,.904,.65,.386][i];zz=[3.91,3.625,3.319,3.104,2.985,2.951][i]
  panel('Ivory vane %02d'%i,cream if i%2==0 else pearl,tip if i<3 else wrist if i<5 else arm,
   [(x1,yy+(y-yy)*f,zz+(z-zz)*f-.105*sin(f*pi),d,h*q) for x1,f,d,q in [(-.09-i*.065,0,.116,.59),(-.24-i*.066,.21,.143,.993),(x+.11,.75,.102,.73),(x+.04,.956,.049,.264),(x,1,.018,.046)]])
 panel('Wing spar',navy,[arm,arm,blend(arm,wrist,.55),wrist,wrist,tip,tip,tip],[(.04,.295,3.32,.287,.331),(.05,.777,3.28,.309,.324),(.092,1.168,3.424,.283,.346),(.142,1.758,3.993,.237,.383),(.137,1.974,4.126,.205,.355),(-.268,3.144,4.689,.152,.303),(-.418,4.223,5.245,.082,.254),(-.445,4.503,5.658,.016,.023)],.046)
 panel('Leading edge',blue,[arm,arm,wrist,wrist,tip,tip,tip],[(.21,.43,3.52,.079,.091),(.29,1.02,3.585,.112,.09),(.314,1.787,4.277,.109,.133),(.283,1.954,4.389,.109,.125),(-.107,3.176,4.911,.084,.089),(-.348,4.216,5.43,.047,.067),(-.445,4.503,5.658,.01,.01)])
 panel('Coverts',navy,[arm,arm,wrist,wrist,wrist],[(0,.45,3.18,.188,.254),(.146,.803,3.153,.205,.279),(.238,1.357,3.334,.173,.329),(.255,1.947,3.697,.13,.44),(-.085,2.325,4.048,.098,.226)])
 panel('Carpal shield',blue,wrist,[(.342,1.385,3.743,.071,.113),(.389,1.462,3.766,.099,.186),(.341,1.819,3.816,.134,.233),(.291,1.896,3.867,.071,.147)])
 panel('Shield pin',cap,wrist,[(.461,1.565,3.81,.028,.045),(.475,1.623,3.82,.033,.058),(.466,1.692,3.835,.021,.04)],.01)
 leg=bone('Hock'+side,(-.118,k*.335,2.681),(-.253,k*.405,2.169),sp)
 foot=bone('Talons'+side,(-.253,k*.405,2.169),(-.09,k*.39,1.97),leg)
 sweep('Tarsus'+side,talon,leg,[(.027,k*.367,2.614,.155,.21),(-.095,k*.419,2.385,.174,.146),(-.286,k*.407,2.187,.101,.109),(-.283,k*.406,2.089,.092,.097)])
 for i in [-1,0,1]:
  y=k*.403+i*.105
  sweep('Curled toe'+side,talon,foot,[(-.294,y,2.2,.071,.096),(-.308,y,2.053,.068,.092),(-.237,y,1.942+.05*abs(i),.068,.078),(-.12,y,1.969+.05*abs(i),.052,.051),(-.084,y,2.064+.05*abs(i),.014,.014)],N=8,be=.015)
 sweep('Hallux'+side,shadow,foot,[(-.283,k*.422,2.173,.072,.063),(-.42,k*.432,2.119,.06,.061),(-.442,k*.424,2.012,.018,.023)])

# The two bill edges share a seam at rest.
def bill(n,m,w,rings,sign):
 shape=[(-1,0),(-.92,.416),(-.577,.79),(0,1),(.577,.79),(.92,.416),(1,0),(.7,-.015),(0,-.024),(-.7,-.015)]
 return profile(n,m,w,rings,shape=[(a,b1*sign) for a,b1 in shape],be=.016)
bill('Culmen',gold,head,[(1.129,0,4.258,.341,.214),(1.369,0,4.257,.361,.297),(1.612,0,4.26,.293,.237),(1.873,0,4.254,.137,.124),(1.962,0,4.22,.024,.042)],1)
bill('Lower bill',amber,jaw,[(1.102,0,4.256,.316,.215),(1.347,0,4.25,.343,.214),(1.635,0,4.251,.237,.149),(1.851,0,4.249,.052,.046)],-1)
for w,sign in [(head,-1),(jaw,1)]:
 profile('Mouth lining',inner,w,[(1.178,0,4.259,.257,.06),(1.39,0,4.255+sign*.009,.284,.035),(1.739,0,4.254,.107,.019)],be=.012)
profile('Tongue',tongue,jaw,[(1.344,0,4.262,.143,.042),(1.49,0,4.285,.145,.052),(1.635,0,4.276,.069,.022)],be=.013)
profile('Gape web',inner,[head,blend(head,jaw,.5),jaw],[(1.36,0,4.308,.157,.299),(1.383,0,4.25,.144,.308),(1.384,0,4.189,.145,.242)],True,be=.014)
for i,(m,points) in enumerate([
 (red,[(-.944,-.19,2.371),(-1.62,-.346,2.072),(-2.59,-.713,2.004),(-3.77,-.944,1.864),(-4.8,-1.11,1.46),(-5.331,-1.084,.879)]),
 (sky,[(-.95,-.139,2.293),(-1.677,-.178,1.963),(-2.36,-.364,1.727),(-3.136,-.616,1.446),(-4.043,-.762,.878),(-4.986,-.842,.004)]),
 (red,[(-.906,.137,2.354),(-1.607,.199,1.897),(-2.29,.177,1.336),(-3.162,.14,.887),(-4.091,-.113,.541),(-4.69,-.338,.382)]),
 (sky,[(-.894,.209,2.414),(-1.531,.418,1.817),(-1.989,.559,1.311),(-2.638,.653,.857),(-3.381,.644,.581),(-3.77,.571,.462)])]):
 b1=bone('Streamer.%d'%i,points[1],points[3],tail)
 b2=bone('Tip.%d'%i,points[3],points[-1],b1)
 path=[];weights=[]
 for j in range(5):
  a,c,d,e=[V(points[min(5,max(0,j+l))]) for l in [-1,0,1,2]]
  for u in range(4):
   t=u/4
   v=.5*(2*c+(d-a)*t+(2*a-5*c+4*d-e)*t*t+(3*c-a-3*d+e)*t**3)
   width=(.117 if i<2 else .105)*min(1,((5-j-t)*1.06)**.61)
   path.append((*v,width*.56,width))
   weights.append(blend(tail,b1,min(1,(j+t)*.72)) if j<2 else blend(b1,b2,min(1,max(0,(j+t-2.3)/1.4))))
 path.append((*points[-1],.011,.014));weights.append(b2)
 o=sweep('Silken fork %d'%i,m,weights,path,N=8,be=.008)
 o.data.materials.append(red if i==1 else navy)
 for p in o.data.polygons:
  if p.center.x/S> -1.59 or (i==1 and p.center.x/S< -4.146):p.material_index=1
arm=b.data.armatures.new('Skybeak flight');rig=b.data.objects.new('Skybeak',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 o.parent=rig;o.modifiers.new('Flight','ARMATURE').object=rig
rig['species']=4;rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.76'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,flap,bend,tilt,bite,feet,drift in [
 (1,'Hover',-9,-6,0,0,0,0),(9,'Rise',10,8,-6,.1,4,1),(17,'Follow',-26,-14,1,0,3,0),(25,'Call',0,0,-10,.94,0,0),(33,'Flap',-35,-11,0,0,2,-1),(40,'Dash',13,10,6,0,0,1),(46,'Sweep',-39,-16,10,.24,6,-.5),(52,'Recover',12,6,2,0,3,1),(61,'Combat',4,14,12,.38,-24,0),(68,'Strike',-18,-10,17,1,-39,-1),(77,'Flinch',18,-7,-14,0,7,1),(87,'Return',-13,0,1,0,1,0),(99,'Chirp',-3,6,-13,.66,2,.8),(109,'Settle',-19,-5,2,0,2,-.65),(121,'Rest',-9,-6,0,0,0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=float(bite);rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,tilt*.72,f);rot(neck,tilt*.28,f)
 rot(tail,drift*4,f)
 for i in range(4):
  rot('Streamer.%d'%i,drift*(5+i),f);rot('Tip.%d'%i,drift*(5-i),f)
 for side,k in [('.R',-1),('.L',1)]:
  rot('Wing'+side,k*flap,f,(1,0,0));rot('Wrist'+side,k*bend*.45,f,(1,0,0));rot('Primaries'+side,k*bend*.55,f,(1,0,0))
  rot('Hock'+side,feet,f);rot('Talons'+side,feet*.39,f)
 pb[root].location=(0,drift*S*.129,0);pb[root].keyframe_insert('location',frame=f)
rig.animation_data.action.name='Skybeak flight and expression study'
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
  dim=(1360,1020) if n in ('Reference','Hover') else (864,648)
  sc.cycles.samples=10
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)
hero=(18,-15,.21);center=(-.62,0,2.77)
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
sc.frame_set(1);view(hero,9.63,center)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(x/S,-7.47+y/S,(z-.20)/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True

b.ops.wm.save_as_mainfile(filepath=str(out/'Skybeak.blend'))
if '--scene' in sys.argv:sys.exit(0)
render('Reference',25,hero,8.88,center)
render('Front',1,(25,0,0),10.74,(0,0,2.7))
render('Side',1,(0,-25,0),9.23,(-1.8,0,2.74))
render('Close',1,hero,3.28,(.785,0,4.26))
render('Attack',68,hero,9.7,center)
if '--proof' in sys.argv:sys.exit(0)
render('Rear',1,(-24,-3,4),10.8,(-.36,0,2.99))
render('Hover',1,hero,9.26,center)
render('Combat',61,hero,10,(-.68,0,3.13))
render('Call',25,hero,3.58,(.792,0,4.26))
render('Icon',25,hero,9.16,center,(144,144))

human.hide_viewport=False;human.hide_render=False
render('Scale',1,(25,0,0),20,(0,-1,5.29))
