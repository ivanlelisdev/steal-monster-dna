import bpy as b, os, sys
from math import *
from mathutils import Vector as V
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D=Path(__file__).resolve().parent
os.chdir(D)
for folder in ['export','qa']: Path(folder).mkdir(exist_ok=True)
assert b.app.background, "Build only in a separate background process"
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
S.unit_settings.system='METRIC'
S.render.engine='CYCLES'
S.cycles.samples=8
S.cycles.use_denoising=True
S.cycles.use_adaptive_sampling=False
S.render.filter_size=1.4
S.view_settings.view_transform='Standard'
S.render.film_transparent=True
S.render.image_settings.file_format='PNG'
S.render.image_settings.color_mode='RGBA'
k=.18
def vec(p): return V(p)*k
def add(obj):
 S.collection.objects.link(obj)
 return obj
def active(obj):
 b.ops.object.select_all(action='DESELECT')
 obj.select_set(True)
 b.context.view_layer.objects.active=obj
arm=add(b.data.objects.new('DunePup',b.data.armatures.new('DunePup • fennec')))
arm['species_id']=7
active(arm)
b.ops.object.mode_set(mode='EDIT')
def bone(name,a,z,parent=None):
 t=arm.data.edit_bones.new(name)
 t.head,t.tail=vec(a),vec(z)
 if parent:t.parent=arm.data.edit_bones[parent]
 return name
bone('Root',(0,0,0),(0,0,.45))
bone('Body',(0,0,.86),(0,0,1.39),'Root')
from mathutils import Matrix
bone('Spine',(0,.54,.88),(0,-.54,1.1),'Body')
bone('Neck',(0,-.54,1.1),(0,-.68,1.66),'Spine')
bone('Head',(0,-.68,1.66),(0,-.68,2.6),'Neck')
bone('Jaw',(0,-1.27,1.93),(0,-1.05,1.93),'Head')
bone('Tail',(0,.68,.77),(0,1.37,1.14),'Body')
bone('Plume',(0,1.37,1.14),(0,1.97,1.46),'Tail')
verts=[];faces=[];uv=[];groups={};tiles=[]
gold='efab4a';cream='ffdfad';ivory='fff0d7';brown='985036';honey='ffbf59';dark='351d22'
def signed(x,e):return copysign(abs(x)**e,x)
def loft(group,color,rows,axis=(1,0,0),n=10,e=.72,rough=.48):
 # Parallel cross sections are sized independently along the two local axes.
 idx=len(tiles);tiles.append((color,rough))
 start=len(verts)
 pos=[V(r[:3]) for r in rows]
 for j,(_,_,_,w,h) in enumerate(rows):
  d=(pos[min(j+1,len(pos)-1)]-pos[max(j-1,0)]).normalized()
  v=d.cross(V(axis)).normalized();u=v.cross(d)
  assert u.length>.99
  for i in range(n):
   t=2*pi*(i+.5)/n
   verts.append(vec(pos[j]+u*w*signed(cos(t),e)+v*h*signed(sin(t),e)))
 groups.setdefault(group,[]).extend(range(start,len(verts)))
 def face(ids,coords):
  faces.append(ids)
  uv.extend([((idx%10+.055+.89*x)/10,(idx//10+.055+.89*y)/10) for x,y in coords])
 for j in range(len(rows)-1):
  for i in range(n):
   a=start+n*j+i;c=start+n*j+(i+1)%n
   x=.69*j/(len(rows)-1);y=.69*(j+1)/(len(rows)-1)
   face([a,c,c+n,a+n],[(x,i/n),(x,(i+1)/n),(y,(i+1)/n),(y,i/n)])
 for j,cy in [(0,.25),(len(rows)-1,.75)]:
  seq=list(range(n)) if j else list(reversed(range(n)))
  face([start+j*n+i for i in seq],[(.87+.11*cos(2*pi*i/n),cy+.2*sin(2*pi*i/n)) for i in seq])
def form(g,col,p,q,w,h=None,axis=(1,0,0),n=10,e=.65,profile=None,rough=.48):
 profile=profile or [(0,.68),(.12,.94),(.37,1),(.74,.98),(.91,.9),(1,.68)]
 loft(g,col,[(*V(p).lerp(V(q),t),w*r,(h or w)*r) for t,r in profile],axis,n,e,rough)
def plate(g,col,p,q,w,h,axis=(1,0,0)):
 form(g,col,p,q,w,h,axis,8,.42,[(0,.78),(.14,1),(.83,1),(1,.8)])
def pad(g,c,p,q,w,h,r=.58):
 form(g,c,p,q,w,h,n=16,e=.94,profile=[(0,.38),(.12,.75),(.38,1),(.62,.99),(.83,.8),(.96,.48),(1,.105)],rough=r)
loft('Spine',brown,[(0,-.97,.95,.22,.27),(0,-.65,.94,.5,.55),(0,-.25,.87,.54,.53),(0,.27,.85,.5,.48),(0,.75,.82,.48,.48),(0,1,.8,.26,.32)],n=14)
form('Spine',cream,(0,-.5,.97),(0,-1.125,.84),.432,.463,n=16,e=.95,profile=[(0,.35),(.35,1),(.65,.95),(.86,.7),(.96,.39),(1,.031)])
form('Neck',cream,(0,-.63,1.08),(0,-.7,1.78),.49,.46)
# Continuous brush with contrasting bands.
brush=[(0,.66,.74,.18,.19),(0,.98,.8,.34,.35),(0,1.22,1.01,.47,.46),(0,1.36,1.26,.54,.52),(0,1.58,1.455,.54,.53),(0,1.89,1.51,.46,.48),(0,2.12,1.44,.35,.37),(0,2.32,1.26,.22,.26),(0,2.43,1.04,.06,.06)]
u0=len(uv)
loft('Tail','b05932',brush,n=12,e=.76)
tiles.extend([(honey,.53),(cream,.62)])
for i in range(u0,len(uv)):
 j=(i-u0)//48
 off=0 if j<3 or 384<=i-u0<396 else 1 if j<5 else 2
 u,v=uv[i];uv[i]=(u+off*.1,v)
for i in groups['Tail'][:]:
 if verts[i].y>1.4*k:
  groups['Tail'].remove(i);groups.setdefault('Plume',[]).append(i)
for side,x in [('.L',1),('.R',-1)]:
 for front in [True,False]:
  y=-.58 if front else .66
  X=x*(.35 if front else .43)
  joint='Fore' if front else 'Rear'
  hip=(X,y,1.03);knee=(X,y+(.04 if front else -.14),.51);ankle=(X,y+(-.09 if front else .06),.21)
  upper=bone(joint+side,hip,knee,'Spine' if front else 'Body')
  shin=bone(joint+'Shin'+side,knee,ankle,upper)
  paw=bone(joint+'Paw'+side,ankle,(X,ankle[1]-.29,.12),shin)
  if front:
   form(upper,ivory,(X,y,1.13),(X,y-.017,.387),.206,.212)
   plate(upper,cream,(X+x*.14,y-.125,.85),(X+x*.14,y-.135,.716),.085,.057)
  else:
   loft(upper,gold,[(X,y,.26,.185,.21),(X,y-.06,.42,.27,.34),(X,y-.04,.72,.31,.41),(X,y,.99,.267,.31),(X,y,1.12,.135,.18)])
   plate(upper,honey,(X+x*.285,y-.113,.89),(X+x*.31,y-.153,.673),.052,.126)
  form(shin,brown if front else gold,knee,(X,ankle[1],.115),.194,.191)
  Y=ankle[1]
  loft(paw,cream if front else gold,[(X,Y-.065,.009,.204,.23),(X,Y-.075,.055,.242,.257),(X,Y-.083,.18,.227,.235),(X,Y,.292,.156,.151)],e=.63)
  for i in [-1,0,1]:
   z=.176-.019*abs(i)
   form(paw,ivory,(X+i*.133,Y-.249,.008),(X+i*.126,Y-.24,z),.084,.123,n=8,profile=[(0,.85),(.22,1),(.68,.95),(1,.57)])
for name,ids in groups.items():
 if 'Paw' in name:
  for i in ids[:10]:verts[i].z=.008*k
  for i in ids[10:]:verts[i].z=max(.008*k,verts[i].z)
# Cranial planes and pale mask
skull=len(verts)
loft('Head',gold,[(0,-.025,2.14,.26,.25),(0,-.16,2.17,.64,.51),(0,-.52,2.19,.864,.651),(0,-.84,2.164,.91,.671),(0,-1.104,2.164,.835,.574),(0,-1.318,2.138,.665,.409),(0,-1.414,2.13,.364,.271),(0,-1.453,2.1,.174,.143),(0,-1.461,2.09,.078,.063)],n=18,e=.85)
loft('Head',ivory,[(0,-.35,1.937,.55,.262),(0,-.79,1.9,.839,.359),(0,-1.061,1.87,.852,.313),(0,-1.31,1.88,.661,.24),(0,-1.45,1.91,.414,.176),(0,-1.5,1.929,.245,.093)],n=16,e=.84)
for v in verts[skull+144:]:
 v.z+=k*max(0,v.z/k-1.84)*(.68*exp(-((abs(v.x/k)-.71)/.164)**2)+.27*exp(-(v.x/k/.26)**2))
for x,side in [(1,'.L'),(-1,'.R')]:
 eye=bone('Eye'+side,(x*.432,-1.335,2.206),(x*.432,-1.55,2.206),'Head')
 for c,y,w,h,r in [('99502b',-1.263,.258,.276,.63),(dark,-1.306,.242,.252,.38),('88422a',-1.343,.204,.216,.27),('23151c',-1.375,.178,.197,.18)]:
  pad(eye,c,(x*.366,y+.131,2.221),(x*.443,y-.113,2.23),w*1.139,h*1.035,r)
 pad(eye,'fffdf5',(x*.453-.057,-1.465,2.29),(x*.453-.057,-1.514,2.29),.059,.062,.22)
 plate('Head',honey,(x*.85,-.989,2.37),(x*.875,-1.06,2.149),.079,.13)
 ear=bone('Ear'+side,(x*.61,-.58,2.34),(x*1.92,-.36,3.88),'Head')
 def leaf(c,rows):
  loft(ear,c,[(x*a,y,z,w,h) for a,y,z,w,h in rows],axis=(0,1,0),n=14,e=.79)
 leaf(honey,[(.47,-.505,2.215,.105,.19),(.8,-.50,2.456,.24,.464),(1.107,-.46,2.763,.264,.626),(1.399,-.419,3.112,.22,.553),(1.679,-.377,3.479,.151,.37),(1.906,-.354,3.814,.064,.116),(1.973,-.35,3.93,.024,.028)])
 leaf('cc5850',[(.677,-.713,2.39,.046,.151),(.957,-.746,2.651,.068,.436),(1.166,-.71,2.859,.067,.493),(1.445,-.63,3.165,.055,.414),(1.677,-.53,3.496,.047,.244),(1.896,-.429,3.812,.012,.023)])
 for a,z,h in [(1.407,2.646,.141),(1.439,3.005,.177)]:
  leaf(cream,[(.659,-.779,2.395,.07,.07),(.94,-.84,2.493+(z-2.65)*.42,.096,h),(a-.161,-.826,z-.076,.071,h*.74),(a,-.78,z,.013,.022)])
# Gold crown stripe, nose and split smiling muzzle
loft('Head',honey,[(0,-.19,2.627,.112,.074),(0,-.55,2.837,.137,.06),(0,-.893,2.841,.171,.078),(0,-1.19,2.691,.18,.096),(0,-1.365,2.501,.139,.065)],n=8,e=.47)
form('Head','511f25',(0,-1.39,1.957),(0,-1.674,1.932),.221,.032)
for x in [-1,1]:
 pad('Head',ivory,(x*.135,-1.248,2.068),(x*.096,-1.709,2.021),.244,.151)
 form('Head','fffceb',(x*.145,-1.591,1.98),(x*.16,-1.578,1.867),.035,.038,profile=[(0,1),(.5,.77),(1,.16)])
loft('Head','331d21',[(0,-1.71,2.046,.035,.035),(0,-1.713,2.118,.142,.083),(0,-1.69,2.171,.135,.073),(0,-1.679,2.186,.073,.05)],n=12)
pad('Jaw',ivory,(0,-1.252,1.836),(0,-1.703,1.873),.271,.115)
pad('Jaw','8b3436',(0,-1.344,1.901),(0,-1.66,1.89),.217,.049)
pad('Jaw','fa726a',(0,-1.379,1.932),(0,-1.654,1.938),.151,.047)
for z,c in [(1.293,'ac4033'),(1.461,'c4533c')]:
 start=len(verts)
 form('Neck',c,(0,-.686,z-.104),(0,-.686,z+.109),.664,.616,n=20,e=.904,rough=.75)
 for v in verts[start:]:
  v.z-=k*(.145+.154*max(0,1-abs(v.x/k)*1.8))*max(0,(-v.y/k-.65)/.66)**2
for side in ['.L','.R']:
 for i in groups['Ear'+side]:
  v=verts[i]
  v.y+=.34*(v.z-2.4*k)+.12*(abs(v.x)-.75*k)
 arm.data.edit_bones['Ear'+side].tail.y+=.65*k
lining=len(verts)
loft('Head','612128',[(0,-1.461,1.886,.176,.113),(0,-1.478,1.916,.187,.127),(0,-1.479,1.945,.189,.128),(0,-1.46,1.977,.185,.121)],n=14)
for v in verts:
 if v.y< -1.51*k and 1.65*k<v.z<2.11*k:
  v.z+=k*(.053*min(1,(v.x/(.22*k))**2)-.009)*min(1,(2.11-v.z/k)/.1)
for i in groups['Tail']+groups['Plume']:
 v=verts[i]
 v.x-=.50*k*max(0,min(1,v.y/k-.83))
 if v.y>2.08*k:v.z-=(v.y-2.08*k)*.58
b.ops.object.mode_set(mode='OBJECT')
mesh=b.data.meshes.new('Dune • faceted coat')
mesh.from_pydata(verts,[],faces)
obj=add(b.data.objects.new('DunePup.Coat',mesh))
mesh.uv_layers.new().data.foreach_set('uv',np.float32(uv).flatten())
assert len(tiles)<=100 and len(uv)==len(mesh.loops)
for name,ids in groups.items():obj.vertex_groups.new(name=name).add(ids,1,'REPLACE')
obj.parent=arm
active(obj)
for f in mesh.polygons:f.use_smooth=True
mod=obj.modifiers.new('Glints','BEVEL')
mod.width=.0019;mod.segments=1;mod.limit_method='ANGLE';mod.angle_limit=.67;mod.use_clamp_overlap=False
mod=obj.modifiers.new('Planes','WEIGHTED_NORMAL')
mod.weight=9
obj.modifiers.new('Rig','ARMATURE').object=arm
mat=b.data.materials.new('Dune • sand and silk')
mat.use_nodes=True;mesh.materials.append(mat)
nodes=mat.node_tree.nodes;links=mat.node_tree.links
bs=nodes.get('Principled BSDF')
rng=np.random.default_rng(8)
N=128
yy,xx=np.mgrid[0:N,0:N]/N
atlas=np.zeros((N*10,N*10,3),dtype=np.uint8)
roughmap=np.zeros((N*10,N*10),dtype=np.uint8)
for i,(c,r) in enumerate(tiles):
 x=i%10*N;y=i//10*N
 noise=rng.normal(0,.65,(N,N))
 rgb=np.array(list(bytes.fromhex(c)))
 fade=1+.075*np.sin(yy*2*pi)+.05*np.cos(xx*7-2.8)
 if r<.3:fade=np.ones_like(xx)
 atlas[y:y+N,x:x+N]=np.clip(rgb*fade[:,:,None]+noise[:,:,None]*1.3,0,255)
 roughmap[y:y+N,x:x+N]=np.clip(255*r+noise*4+9*np.cos(yy*6),0,255)
for a,key in [(atlas,'Base Color'),(roughmap,'Roughness')]:
 path=str(D/'export'/(key.replace(' ','')+'.png'))
 Image.fromarray(np.flipud(a)).save(path)
 t=nodes.new('ShaderNodeTexImage');t.location=(-610,280 if a is atlas else -100)
 t.image=b.data.images.load(path)
 if a is roughmap:t.image.colorspace_settings.name='Non-Color'
 t.image.pack()
 links.new(t.outputs[0],bs.inputs[key])
S.world=b.data.worlds.new('Day');S.world.color=(.39,.37,.38)
def aim(o,target):
 o.rotation_euler=(vec(target)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,col in [((-4,-4,8),35,(1,.85,.71)),((5,-3,4),19,(.8,.89,1)),((0,4,6),42,(1,.89,.75))]:
 l=add(b.data.objects.new('Softbox',b.data.lights.new('Area','AREA')))
 l.location=vec(pos);l.data.energy=power*.315;l.data.size=1.1;l.data.color=col;aim(l,(0,0,1))
cam=add(b.data.objects.new('Portrait',b.data.cameras.new('Studio')))
S.camera=cam;cam.data.type='ORTHO'
def render(name,angle,el=10,w=520,scale=6.8,target=(0,.24,1.94)):
 cam.location=vec(target)+V((sin(radians(angle))*cos(radians(el)),-cos(radians(angle))*cos(radians(el)),sin(radians(el))))*4
 aim(cam,target);cam.data.ortho_scale=scale*k
 S.render.resolution_x=S.render.resolution_y=w;S.render.resolution_percentage=100
 S.render.filepath=str(D/'qa'/(name+'.png'))
 b.ops.render.render(write_still=True)
def white(n):
 im=Image.open('qa/'+n+'.png').convert('RGBA')
 bg=Image.new('RGB',im.size,'#fafbff');bg.paste(im,mask=im.getchannel('A'));return bg
for i in groups['Tail']+groups['Plume']:
 f=min(1,max(0,(verts[i].y/k-1.02)/.83))
 for name,w in [('Tail',1-f),('Plume',f)]:
  if w:obj.vertex_groups[name].add([i],w,'REPLACE')
  else:obj.vertex_groups[name].remove([i])
for j,w in enumerate([1,.68,.33,0]):
 ids=list(range(lining+j*14,lining+(j+1)*14))
 obj.vertex_groups['Head'].add(ids,1-w,'REPLACE')
 obj.vertex_groups['Jaw'].add(ids,w,'REPLACE')
P=arm.pose.bones
for p in P:p.rotation_mode='XYZ'
arm['JawOpen']=0.
arm.id_properties_ui('JawOpen').update(min=0,max=1,description='Closed to happy bark')
dr=P['Jaw'].driver_add('rotation_euler',0).driver
var=dr.variables.new();var.name='opening';var.targets[0].id=arm;var.targets[0].data_path='["JawOpen"]'
dr.expression='opening*0.46'
def show(v):
 arm['JawOpen']=v;arm.update_tag();b.context.view_layer.update()
if 'draft' in sys.argv:
 S.cycles.samples=4
 for n,a in [('Rest',0),('Hero',-39),('Side',-90),('Back',180)]:
  show(0 if not a else 1)
  render(n,a,6,320,4.9)
 out=Image.new('RGB',(640,640))
 for i,n in enumerate(['Rest','Hero','Side','Back']):out.paste(white(n),(320*(i%2),320*(i//2)))
 out.save('qa/draft.jpg',quality=95)
 sys.exit()
def key(frame,opening=0):
 show(opening)
 arm.keyframe_insert(data_path='["JawOpen"]',frame=frame)
 for p in P:
  if p.name!='Jaw':
   for prop in ('location','rotation_euler','scale'):p.keyframe_insert(prop,frame=frame,group=p.name)
def reset():
 for p in P:
  if p.name!='Jaw':p.matrix_basis=Matrix.Identity(4)
key(1)
P['Head'].rotation_euler.x=.043
P['Tail'].rotation_euler.z=.115
P['Plume'].rotation_euler.z=.095
key(12,1)
reset();key(23)
P['Head'].rotation_euler.x=-.17
P['Neck'].rotation_euler.x=-.06
for name in ['Ear.L','Ear.R']:P[name].rotation_euler.x=.26
P['Tail'].rotation_euler.x=.23
key(33,.67)
reset();key(43)
for j in range(25):
 t=2*pi*j/24
 for side,sign in [('.L',1),('.R',-1)]:
  for kind,f in [('Fore',sign),('Rear',-sign)]:
   q=P[kind+side]
   m=q.bone.matrix_local.to_3x3()
   q.location=m.transposed()@vec((0,.122*f*sin(t),.096*max(0,f*cos(t))))
 P['Plume'].rotation_euler.z=.12*sin(t)
 key(48+j)
reset();key(76)
for name in ['Eye.L','Eye.R']:P[name].scale.z=.075
key(80);reset();key(84)
S.frame_end=84;S.render.fps=24
for f,name in [(1,'Rest'),(12,'Happy'),(33,'Guard'),(48,'Trot'),(80,'Blink')]:S.timeline_markers.new(name,frame=f)
arm.animation_data.action.name='Dune Pup • pose tests'
for frame in range(48,73):
 S.frame_set(frame)
 heights=[]
 for n,ids in groups.items():
  if 'Paw' in n:
   p=P[n];transform=p.matrix@p.bone.matrix_local.inverted()
   heights.append(min((transform@verts[i]).z for i in ids))
 assert min(heights)>-.002 and sum(h<.004 for h in heights)>=2,(frame,heights)
for frame,angle in [(12,.46),(1,0)]:
 S.frame_set(frame)
 assert abs(P['Jaw'].rotation_euler.x-angle)<.001
for n,p,parent in [('Horns',(0,-.85,2.86),'Head'),('Back',(0,.25,1.38),'Spine'),('Accessories',(0,-1.32,1.45),'Neck')]:
 o=add(b.data.objects.new(n,None));o.empty_display_size=.012
 o.parent=arm;o.parent_type='BONE';o.parent_bone=parent
 b.context.view_layer.update();o.matrix_world=Matrix.Translation(vec(p))
size=list(obj.dimensions)
hierarchy={p.name:p.parent.name if p.parent else None for p in arm.data.bones}
assert all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in mesh.vertices)
assert all(0<=c<=1 for t in mesh.uv_layers.active.data for c in t.uv)
cam.location=vec((0,.24,1.94))+V((-.61,-.78,.13))*4
aim(cam,(0,.24,1.94));cam.data.ortho_scale=4.9*k
S.render.resolution_x=S.render.resolution_y=900
S.render.resolution_percentage=100
S.cycles.samples=32
b.context.preferences.filepaths.save_version=0
active(arm)
b.ops.wm.save_as_mainfile(filepath=str(D/'DunePup.blend'))
active(obj)
for key in ['BEVEL','WEIGHTED_NORMAL']:
 m=next(i for i in obj.modifiers if i.type==key)
 b.ops.object.modifier_apply(modifier=m.name)
arm.select_set(True)
file=str(D/'export/DunePup.glb')
tri=sum(len(f.vertices)-2 for f in mesh.polygons)
b.ops.export_scene.gltf(filepath=file,use_selection=True,export_animations=True,export_force_sampling=True,export_extras=True)

b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=file)
rig=next(o for o in b.context.scene.objects if o.type=='ARMATURE')
model=next(o for o in b.context.scene.objects if o.type=='MESH')
assert set(groups)<=set(rig.data.bones.keys())
assert len(model.data.uv_layers) and len(model.data.materials)==1
assert len(model.data.polygons)==tri,(tri,len(model.data.polygons))
assert max(abs(x-y) for x,y in zip(size,model.dimensions))<.01,(size,model.dimensions)
assert hierarchy=={p.name:p.parent.name if p.parent else None for p in rig.data.bones}
assert b.data.actions and len([im for im in b.data.images if im.packed_file])>=2
Path('qa/checks.txt').write_text(f'Blender {b.app.version_string} | Dune Pup 7 | XYZ metres {size} | {len(hierarchy)} bones | {tri} triangles | GLB hierarchy, UVs, material, bounds and animation checked. Paw contact sampled 48-72.\n')
b.ops.wm.open_mainfile(filepath=str(D/'DunePup.blend'))
S=b.context.scene;cam=S.camera
assert all(im.packed_file for im in b.data.images if im.source=='FILE')
arm=b.data.objects['DunePup'];obj=b.data.objects['DunePup.Coat']
S.cycles.samples=7
for n,a,e,f in [('Hero',-40,6,12),('Front',0,4,12),('Side',-90,3,12),('RearAngle',-141,7,1),('Back',180,5,1),('Top',0,90,1),('Rest',-40,6,1),('Guard',-32,8,33),('Stride',-70,9,51),('Icon',-41,29,12)]:
 S.frame_set(f);render(n,a,e,768 if n=='Hero' else 160 if n=='Icon' else 448,5.1 if n=='Top' else 4.77)
for f,n in [(1,'Closed'),(12,'Open')]:
 S.frame_set(f);render(n,-15,1,460,2.4,(0,-1,2.106))
S.frame_set(1)
half=[(0,1.8),(.075,1.78),(.098,1.69),(.08,1.59),(.055,1.56),(.212,1.5),(.26,1.43),(.34,.86),(.278,.82),(.184,1.26),(.146,1.13),(.19,.92),(.162,.13),(.202,0),(.06,0),(.026,.79),(0,.82)]
profile=half+[(-x,z) for x,z in half[-2:0:-1]]
mesh=b.data.meshes.new('Temporary human')
mesh.from_pydata([(x-.61,0,z) for x,z in profile],[],[list(reversed(range(len(profile))))])
human=b.data.objects.new('1.80 m',mesh)
S.collection.objects.link(human)
b.context.view_layer.update()
assert abs(human.dimensions.z-1.8)<.001 and .6<obj.dimensions.z<.85
camera=S.camera
camera.location=(0,-5,.91)
camera.rotation_euler=(1.5707963,0,0)
camera.data.ortho_scale=2
mat=b.data.materials.new('Scale silhouette')
mat.diffuse_color=(.045,.063,.1,1)
mesh.materials.append(mat)
arm.location.x=.45
S.cycles.samples=5
S.render.resolution_x=S.render.resolution_y=450
S.render.filepath=str(Path('qa/Scale.png').resolve())
b.ops.render.render(write_still=True)

def sheet(items,cols,name,w=320):
 out=Image.new('RGB',(cols*w,((len(items)+cols-1)//cols)*(w+32)),'white')
 for i,label in enumerate(items):
  im=white(label) if isinstance(label,str) else label
  im.thumbnail((w,w))
  x,y=i%cols*w,i//cols*(w+32)
  out.paste(im,(x+(w-im.width)//2,y+(w-im.height)//2))
  ImageDraw.Draw(out).text((x+w//2,y+w+11),label if isinstance(label,str) else 'Reference',fill='#182950',anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',17))
 out.save('qa/'+name+'.jpg',quality=96)
names=['Hero','Front','Side','RearAngle','Back','Top']
sheet(names,3,'Turnaround',408)
sheet(['Rest','Closed','Open','Guard','Stride','Scale','Icon','Hero'],4,'Review',258)
ref=Image.open('../../concepts/DunePup-Turnaround.png')
sheet([ref.crop((512*i,81,512*i+512,464)) for i in range(3)]+names[:3],3,'Comparison')
