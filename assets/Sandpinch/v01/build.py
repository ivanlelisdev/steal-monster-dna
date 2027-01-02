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
arm=add(b.data.objects.new('Sandpinch',b.data.armatures.new('Sandpinch • articulated shell')))
arm['species_id']=8
active(arm)
b.ops.object.mode_set(mode='EDIT')
def bone(name,a,z,parent=None):
 t=arm.data.edit_bones.new(name)
 t.head,t.tail=vec(a),vec(z)
 if parent:t.parent=arm.data.edit_bones[parent]
 return name
bone('Root',(0,0,0),(0,0,.45))
bone('Body',(0,0,.86),(0,0,1.39),'Root')
bone('Spine',(0,0,1.1),(0,.87,1.25),'Body')
bone('Head',(0,-.13,1.24),(0,-1.24,1.22),'Body')
bone('Brow',(0,-1.26,1.54),(0,-1.26,1.77),'Head')
verts=[];faces=[];uv=[];groups={};tiles=[]
brown='70382c'; red='914e3d';dark='442021';gold='ed9021';sun='ffa936';edge='b95c18'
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
# Primary volumes
loft('Body',brown,[(0,-.61,1.18,.62,.5),(0,-.28,1.23,.85,.64),(0,.33,1.19,.85,.65),(0,.84,1.17,.72,.55),(0,1.21,1.16,.46,.34)],n=12)
loft('Head',brown,[(0,-1.54,1.14,.39,.28),(0,-1.45,1.19,.65,.46),(0,-1.18,1.23,.8,.62),(0,-.69,1.28,.86,.65),(0,-.32,1.29,.77,.58),(0,-.19,1.29,.61,.49)],n=12,e=.66)
plate('Head',red,(0,-1.13,1.85),(0,-.48,1.96),.245,.085)
for i in range(2):
 y=-.28+i*.56
 form('Spine',gold,(0,y,1.39),(0,y+.52,1.38),.826-i*.075,.55-i*.04,n=12,e=.61)
# Curved articulated tail
points=[(0,.77,1.18),(0,1.37,1.33),(0,1.85,1.83),(0,2.03,2.48),(0,1.87,3.12),(0,1.36,3.60),(0,.68,3.67),(0,.12,3.4)]
def sweep(y,z):return y-.52*max(0,min(1,(z-1.6)/1.65))
points=[(x,sweep(y,z),z) for x,y,z in points]
par='Spine'
for i,(a,z) in enumerate(zip(points,points[1:])):
 par=bone('Tail' if not i else 'Tail.%02d'%i,a,z,par)
 d=(V(z)-V(a)).normalized()
 form(par,dark,V(a)-d*.13,V(z)+d*(.02 if i==6 else .13),.298)
 form(par,[brown,sun,brown,gold,brown,red,gold][i],V(a)-d*.07,V(z)+d*.06,.435 if i in (0,3,6) else .404,n=10,e=.59)
 if i==4:plate(par,gold,(0,1.60,3.40),(0,1.11,3.81),.31,.097)
 if i in (3,6):
  for s in [-1,1]:
   c=V(a).lerp(V(z),.5)+V((s*.42,0,0))
   plate(par,sun,c-d*.13,c+d*.13,.05,.133)
bone('Sting',points[-1],(0,-1.07,2.51),par)
loft('Sting',gold,[(0,-.21,3.52,.26,.29),(0,-.47,3.33,.35,.314),(0,-.75,3.04,.236,.22),(0,-.96,2.73,.126,.13),(0,-1.07,2.51,.023,.024)],n=9)

for s,side in [(-1,'.R'),(1,'.L')]:
 plate('Head',red,(s*.51,-.94,1.81),(s*.51,-.59,1.86),.132,.063)
 eye=bone('Eye'+side,(s*.4,-1.44,1.23),(s*.4,-1.64,1.23),'Head')
 for col,y,w,h,r in [(dark,-1.421,.335,.345,.52),('170f16',-1.458,.306,.312,.24),('090912',-1.51,.258,.258,.2)]:
  form(eye,col,(s*.36,y+.16,1.265),(s*.417,y-.136,1.264),w,h,n=16,e=.91,profile=[(0,.65),(.35,1),(.66,.947),(.86,.74),(.97,.44),(1,.17)],rough=r)
 form(eye,'fffffc',(s*.43-.038,-1.615,1.36),(s*.43-.038,-1.672,1.36),.066,.071,n=12,e=1,rough=.16)
 # Tapered amber mouth plates follow the lower cheek.
 loft('Head','da791d',[(s*.21,-1.481,.824,.03,.042),(s*.303,-1.473,.88,.111,.093),(s*.446,-1.424,.932,.119,.11),(s*.565,-1.348,.958,.072,.073)],(0,1,0),10,.68)
 loft('Brow',sun,[(s*.008,-1.595,1.422,.11,.124),(s*.21,-1.574,1.498,.133,.123),(s*.49,-1.481,1.622,.14,.106),(s*.68,-1.34,1.641,.082,.048)],(0,1,0),8,.5)
 for i in range(3):
  if i==0:
   # Anterior legs fold beneath the cheeks, with exposed gold cuffs.
   a=(s*.46,-.85,1.17);m=(s*.57,-1.41,1.095)
   h=(s*.764,-1.679,.817);t=(s*.861,-1.924,.015)
  else:
   a=(s*.59,-.59+i*.599,1.06);m=(s*(1.06+.09*i),-.84+i*.883,1.59-i*.066)
   h=(s*(1.43+i*.118),-1.09+i*1.054,.869)
   t=(s*(1.54+i*.215),-1.28+i*1.272,.012)
  g=bone('Hip%d'%i+side,a,m,'Body')
  form(g,brown,V(a),V(a).lerp(V(m),1.14),.215,.215,(0,1,0))
  g=bone('Knee%d'%i+side,m,h,g)
  if i==0:
   form(g,sun,V(m).lerp(V(h),-.08),V(m).lerp(V(h),1.06),.169,.171,(0,1,0))
  else:
   form(g,'d7852a',V(m).lerp(V(h),-.09),V(m).lerp(V(h),1.01),.207,.193,(0,1,0))
   plate(g,gold,V(m).lerp(V(h),.18)+V((s*.133,0,.089)),V(m).lerp(V(h),.63)+V((s*.133,0,.089)),.13,.068,(0,1,0))
  g=bone('Foot%d'%i+side,h,t,g)
  loft(g,'915038',[(*V(h).lerp(V(t),-.14),.116,.118),(*h,.16,.159),(*(V(h).lerp(V(t),.38)+V((s*.045,0,0))),.146,.135),(*V(h).lerp(V(t),.87),.07,.066),(*t,.031,.033)],(0,1,0),9)
 a=(s*.57,-.6,1.23);j=(s*1.56,-1.12,1.59);p=(s*1.625,-1.96,1.015)
 g=bone('Arm'+side,a,j,'Body')
 form(g,brown,a,V(a).lerp(V(j),1.13),.236,.245,(0,1,0))
 g=bone('Elbow'+side,j,p,g)
 form(g,'804032',V(j).lerp(V(p),-.13),p,.282,.296)
 g=bone('Palm'+side,p,(s*1.61,-2.54,.83),g)
 form(g,brown,(s*1.63,-1.54,1.2),(s*1.635,-2.55,.822),.497,.492)
 form(g,gold,(s*1.63,-1.73,1.285),(s*1.63,-2.618,1.021),.56,.456,e=.59)
 plate(g,sun,(s*1.654,-2.027,1.657),(s*1.654,-2.324,1.558),.112,.052)
 # Outer hook and opposable inner finger
 loft(g,gold,[(s*1.85,-2.25,1.054,.266,.288),(s*1.866,-2.57,.93,.337,.29),(s*1.782,-2.846,.628,.29,.264),(s*1.48,-3.041,.311,.193,.199),(s*1.153,-3.177,.117,.092,.094),(s*.968,-3.218,.069,.022,.019)],(0,0,1),10)
 finger=bone('Pincer'+side,(s*1.34,-2.31,1.073),(s*1.056,-3.047,.438),g)
 loft(finger,'e99220',[(s*1.37,-2.19,1.064,.18,.172),(s*1.269,-2.497,.989,.224,.21),(s*1.062,-2.765,.828,.158,.165),(s*.871,-3.019,.646,.064,.067),(s*.821,-3.083,.56,.017,.014)],n=9)
loft('Brow',sun,[(0,-1.535,1.53,.24,.107),(0,-1.613,1.43,.207,.105),(0,-1.651,1.274,.127,.082),(0,-1.669,1.102,.066,.039)],n=8,e=.45)
for joint in arm.data.edit_bones:
 for pt in (joint.head,joint.tail):
  if joint.name.startswith(('Head','Brow','Eye')):
   pt.z+=.215*k
   pt.y-=.09*k
   if joint.name.startswith('Eye'):pt.x*=1.16
  if joint.name.startswith(('Palm','Pincer','Elbow')) or (joint.name.startswith('Arm') and abs(pt.x)>k):
   pt.z*=.84
b.ops.object.mode_set(mode='OBJECT')
for name,ids in groups.items():
 for i in ids:
  v=verts[i]
  if name.startswith('Pincer'):
   v.z+=.41*max(0,-v.y-2.32*k)
   v.y-=.32*max(0,-v.y-2.32*k)
  if name.startswith('Palm') and v.z<.7*k:
   v.y-=.28*(.7*k-v.z)
  if name in ('Head','Brow','Eye.L','Eye.R'):
   v.y-=.09*k
   v.z+=.215*k
  if name.startswith('Eye'):
   v.x*=1.16
   v.y+=.43*(abs(v.x)-.47*k)
  if name.startswith(('Palm','Pincer','Elbow','Arm')):
   v.z*=.84
mesh=b.data.meshes.new('Dune • segmented armor')
mesh.from_pydata(verts,[],faces)
obj=add(b.data.objects.new('Sandpinch.Shell',mesh))
mesh.uv_layers.new().data.foreach_set('uv',np.float32(uv).flatten())
assert len(tiles)<=100 and len(uv)==len(mesh.loops)
for name,ids in groups.items():obj.vertex_groups.new(name=name).add(ids,1,'REPLACE')
obj.parent=arm
active(obj)
for f in mesh.polygons:f.use_smooth=True
mod=obj.modifiers.new('Glints','BEVEL')
mod.width=.0019;mod.segments=1;mod.limit_method='ANGLE';mod.angle_limit=.67;mod.use_clamp_overlap=False
mod=obj.modifiers.new('Planes','WEIGHTED_NORMAL')
mod.weight=35
obj.modifiers.new('Exoskeleton','ARMATURE').object=arm
mat=b.data.materials.new('Dune • ochre chitin')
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
S.world=b.data.worlds.new('Day');S.world.color=(.23,.25,.32)
def aim(o,target):
 o.rotation_euler=(vec(target)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,col in [((-4,-4,8),35,(1,.85,.71)),((5,-3,4),19,(.8,.89,1)),((0,4,6),42,(1,.89,.75))]:
 l=add(b.data.objects.new('Softbox',b.data.lights.new('Area','AREA')))
 l.location=vec(pos);l.data.energy=power*.42;l.data.size=1.1;l.data.color=col;aim(l,(0,0,1))
cam=add(b.data.objects.new('Portrait',b.data.cameras.new('Studio')))
S.camera=cam;cam.data.type='ORTHO'
def render(name,angle,el=10,w=520,scale=6.8,target=(0,-.44,1.92)):
 cam.location=vec(target)+V((sin(radians(angle))*cos(radians(el)),-cos(radians(angle))*cos(radians(el)),sin(radians(el))))*4
 aim(cam,target);cam.data.ortho_scale=scale*k
 S.render.resolution_x=S.render.resolution_y=w;S.render.resolution_percentage=100
 S.render.filepath=str(D/'qa'/(name+'.png'))
 b.ops.render.render(write_still=True)
def white(n):
 im=Image.open('qa/'+n+'.png').convert('RGBA')
 bg=Image.new('RGB',im.size,'#fafbff');bg.paste(im,mask=im.getchannel('A'));return bg
if 'draft' in sys.argv:
 for n,a in [('Hero',39),('Side',90),('Front',0)]:render(n,a,7,340)
 out=Image.new('RGB',(1020,340))
 for i,n in enumerate(['Hero','Side','Front']):out.paste(white(n),(340*i,0))
 out.save('qa/draft.jpg',quality=95)
 sys.exit()
from mathutils import Matrix
P=arm.pose.bones
for p in P:p.rotation_mode='XYZ'
def keys(f):
 for p in P:
  for key in ['rotation_euler','location','scale']:p.keyframe_insert(key,frame=f,group=p.name)
def reset():
 for p in P:p.rotation_euler=(0,0,0);p.location=(0,0,0);p.scale=(1,1,1)
keys(1)
P['Head'].rotation_euler.x=-.09
P['Brow'].location.y=-.008
for side,s in [('.L',1),('.R',-1)]:
 P['Arm'+side].rotation_euler.x=.31
 P['Pincer'+side].rotation_euler.z=s*.18
P['Tail.02'].rotation_euler.x=.115
P['Tail.03'].rotation_euler.x=.08
keys(14);reset();keys(27)
for f in range(31,56,2):
 for i in range(3):
  for side,s in [('.L',1),('.R',-1)]:
   t=2*pi*(f-31)/24+pi*(i+(s<0))
   hip=P['Hip%d'%i+side];m=hip.bone.matrix_local.to_3x3()
   hip.rotation_euler=(m.transposed()@Matrix.Rotation(s*.15*sin(t),3,'Z')@m).to_euler()
   hip.location=m.transposed()@V((0,0,.022*max(0,cos(t))))
 keys(f)
reset();keys(61)
for side in ['.L','.R']:P['Eye'+side].scale.z=.09
keys(65);reset();keys(69)
S.frame_end=69;S.render.fps=24
for n,f in [('Rest',1),('Guard',14),('Recover',27),('Tripod',31),('Blink',65)]:S.timeline_markers.new(n,frame=f)
arm.animation_data.action.name='Guard • Tripod • Blink'
for f in range(31,56):
 S.frame_set(f)
 heights=[]
 for name,indices in groups.items():
  if name.startswith('Foot'):
   p=P[name]
   transform=p.matrix@p.bone.matrix_local.inverted()
   heights.append(min((transform@verts[i]).z for i in indices))
 assert min(heights)>-.004 and sum(h<.006 for h in heights)>=3,heights
S.frame_set(1)
size=list(obj.dimensions)
for n,loc,parent in [('Accessories',(0,-1.64,1.46),'Head'),('Horns',(0,-.8,2),'Head'),('Back',(0,.31,1.96),'Spine')]:
 o=add(b.data.objects.new(n,None));o.empty_display_size=.015
 o.parent=arm;o.parent_type='BONE';o.parent_bone=parent
 b.context.view_layer.update()
 o.matrix_world=Matrix.Translation(vec(loc))
cam.location=vec((0,-.44,1.92))+V((.55,-.815,.17))*4
aim(cam,(0,-.44,1.92));cam.data.ortho_scale=6.8*k
S.render.resolution_x=S.render.resolution_y=900
S.render.resolution_percentage=100
S.cycles.samples=32
b.context.preferences.filepaths.save_version=0
active(arm)
b.ops.wm.save_as_mainfile(filepath=str(D/'Sandpinch.blend'))
active(obj)
for key in ['BEVEL','WEIGHTED_NORMAL']:
 m=next(i for i in obj.modifiers if i.type==key)
 b.ops.object.modifier_apply(modifier=m.name)
arm.select_set(True)
file=str(D/'export/Sandpinch.glb')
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
Path('qa/checks.txt').write_text(f'Blender {b.app.version_string} | ID 8 | candidate only\nRest XYZ meters {size}\nGLB reimport: {tri} triangles, {len(rig.data.bones)} bones, one material. Verified UV, dimensions, weighted bone names and tripod contacts.\n',encoding='utf8')
b.ops.wm.open_mainfile(filepath=str(D/'Sandpinch.blend'))
S=b.context.scene;cam=S.camera
assert all(im.packed_file for im in b.data.images if im.source=='FILE')
S.cycles.samples=12
for n,a,e in [('Hero',29,8),('Front',0,6),('Side',90,5),('Rear',180,7),('RearAngle',139,11),('Top',0,90)]:
 render(n,a,e,768 if n=='Hero' else 512,7.15 if n=='RearAngle' else 6.6)
render('Face',8,4,440,2.63,(0,-1.32,1.44))
S.frame_set(14);render('Guard',34,11,480,6.8)
S.frame_set(1)
render('Gameplay',28,36,160,7)
