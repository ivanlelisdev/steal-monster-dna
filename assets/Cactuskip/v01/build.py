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
S.cycles.samples=5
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
arm=add(b.data.objects.new('Cactuskip',b.data.armatures.new('Cactuskip • desert hare')))
arm['species_id']=9
active(arm)
b.ops.object.mode_set(mode='EDIT')
def bone(name,a,z,parent=None):
 t=arm.data.edit_bones.new(name)
 t.head,t.tail=vec(a),vec(z)
 if parent:t.parent=arm.data.edit_bones[parent]
 return name
from mathutils import Matrix
assert b.app.version[:2]==(4,3)
def joint(n,p,parent='Root'):
 return bone(n,p,V(p)+V((0,.23,0)),parent)
joint('Root',(0,0,0),None)
joint('Body',(0,0,.8))
joint('Spine',(0,.18,.86),'Body')
joint('Neck',(0,-.51,1.03),'Spine')
joint('Head',(0,-.76,1.31),'Neck')
joint('Jaw',(0,-1.16,1.31),'Head')
joint('Tail',(0,.94,.86),'Body')
joint('Blossom',(0,1.26,1.13),'Tail')
verts=[];faces=[];uv=[];groups={};tiles=[]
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
leaf='85bd19';lime='b3d932';deep='639913';cream='ffe4b5';milk='fff3ca';gold='ffed79'
H='Head'
loft('Spine',leaf,[(0,-.88,.97,.34,.35),(0,-.61,.91,.56,.55),(0,-.18,.85,.62,.59),(0,.32,.84,.61,.57),(0,.79,.84,.57,.54),(0,1.06,.82,.39,.4),(0,1.12,.83,.19,.22)],n=16,e=.85)
pad('Neck',cream,(0,-.755,.493),(0,-1.042,1.481),.347,.259)
pad('Neck',leaf,(0,-.46,.82),(0,-.88,1.56),.47,.39)
plate('Body',lime,(0,.44,1.32),(0,.44,1.46),.16,.18)
loft(H,'99c928',[(0,-1.66,1.54,.275,.29),(0,-1.57,1.52,.51,.46),(0,-1.34,1.54,.67,.57),(0,-1.02,1.55,.71,.61),(0,-.72,1.54,.61,.54),(0,-.55,1.52,.43,.4),(0,-.47,1.5,.23,.23)],n=20,e=.9)
loft(H,lime,[(0,-.92,2.09,.15,.085),(0,-1.25,2.13,.234,.08),(0,-1.49,2.04,.2,.082),(0,-1.58,1.94,.134,.066)],n=8,e=.45)
# Pale cheeks sweep from the jaw hinge into the split upper lip.
# A continuous facial bib with a curved lip edge shared by the jaw.
def smile(x):
 a=min(1,abs(x)/.255)
 return 1.354-.039*sin(a*pi)+.045*a**4
def bib(owner,rows,lower):
 start=len(verts)
 loft(owner,'ffeaca',[(0,y,1.35,w,h) for y,w,h in rows],n=32,e=.86)
 for i,v in enumerate(verts[start:]):
  y,w,h=rows[i//32]
  x=v.x/k
  f=(v.z/k-1.35)/h
  z=smile(x)-max(0,abs(x)-.25)*.016
  if lower:v.z=k*(z+.019+h*(min(.21,f)-.21)*.84)
  else:v.z=k*(z-.012+h*(max(-.23,f)+.23)*.81)
  v.y+=k*(.48*x*x)
bib(H,[(-1.23,.672,.131),(-1.49,.65,.163),(-1.68,.54,.181),(-1.82,.397,.219),(-1.902,.278,.181),(-1.929,.157,.11),(-1.934,.039,.042)],False)
jawStart=len(verts)
bib('Jaw',[(-1.23,.66,.264),(-1.49,.648,.294),(-1.68,.536,.283),(-1.82,.392,.208),(-1.902,.279,.126),(-1.929,.155,.075),(-1.934,.037,.023)],True)
for s,side in [(1,'.L'),(-1,'.R')]:
 def p(x,y,z):return (s*x,y,z)
 eye=joint('Eye'+side,p(.366,-1.57,1.687),H)
 for c,y,w,h,r in [('719713',-1.564,.25,.271,.55),('321e16',-1.59,.214,.234,.42),('fffbed',-1.60,.199,.22,.32),('623419',-1.631,.175,.206,.24),('201614',-1.654,.138,.159,.19)]:
  mid=V(p(.378 if r>.26 else .364,y,1.685))
  axis=V((s*.53,-.85,0))
  pad(eye,c,mid-axis*.123,mid+axis*(.048 if r>.3 else .059),w,h,r)
 pad(eye,'fffef7',(s*.383-.033,-1.659-s*.019,1.765),(s*.398-.033,-1.719-s*.019,1.775),.048,.048,.17)
 plate(H,gold,p(.622,-1.17,1.57),p(.738,-1.213,1.57),.116,.123,(0,1,0))
 ear=joint('Ear'+side,p(.39,-.87,1.93),H)
 # Leaf blade, recessed coral lining and thick green lip.
 base=V(p(.31,-.97,1.818))
 direction=V(p(1.175,1.56,1.125))
 u=direction.cross(V((0,-1,0))).normalized()
 v=direction.normalized().cross(u)
 # Continuous rim and recessed lining share their boundary vertices.
 cross=[(-1,0),(-.96,-.54),(-.75,-.92),(-.64,-.89),(-.58,-.53),(0,-.41),(.58,-.53),(.64,-.89),(.75,-.92),(.96,-.54),(1,0),(.8,.6),(.42,.91),(0,1),(-.42,.91),(-.8,.6)]
 sections=[(0,.085,.074),(.106,.186,.121),(.164,.229,.139),(.32,.322,.177),(.54,.365,.19),(.724,.303,.155),(.91,.138,.086),(1,.016,.015)]
 start=len(verts)
 ui=len(uv)
 loft(ear,'8ab624',[(*(base+direction*t),w,h) for t,w,h in sections],axis=u,n=16)
 tiles.append(('ee7178',.59))
 for j,(t,w,h) in enumerate(sections):
  for i,(a,z) in enumerate(cross):
   if 3<=i<=7 and j in (2,6):a*=.18
   verts[start+16*j+i]=vec(base+direction*t+u*w*a+v*(z*h-.053*sin(pi*t)))
  if 2<=j<6:
   for i in range(3,7):
    index=ui+4*(j*16+i)
    for m in range(index,index+4):
     x0,y0=uv[m]
     uv[m]=((x0+.1)%1,y0+(.1 if (len(tiles)-1)%10==0 else 0))

 loft(H,'472428',[(s*a,-1.942+.46*a*a+.033*(a/.25)**4,smile(a),r,r) for a,r in [(0,.007),(.06,.007),(.12,.007),(.175,.007),(.207,.006),(.235,.003)]],(0,0,1),6)

 form(H,'fffce9',p(.049,-1.866,1.337),p(.049,-1.865,1.288),.046,.023,n=8)
 fore=joint('Fore'+side,p(.411,-.48,.88),'Spine')
 wrist=joint('Wrist'+side,p(.411,-.6,.51),fore)
 paw=joint('Paw'+side,p(.411,-.76,.207),wrist)
 pad(fore,leaf,p(.411,-.45,1.105),p(.411,-.62,.345),.238,.236)
 pad(wrist,'83b51b',p(.411,-.55,.63),p(.411,-.79,.151),.20,.199)
 plate(wrist,gold,p(.411,-.702,.391),p(.411,-.919,.421),.139,.132)
 haunch=joint('Thigh'+side,p(.528,.59,.81),'Body')
 hock=joint('Hock'+side,p(.543,.38,.48),haunch)
 hind=joint('HindPaw'+side,p(.55,.779,.184),hock)
 pad(haunch,'79ac14',p(.52,.45,.085),p(.53,.62,1.327),.372,.536)
 pad(hock,deep,p(.536,.14,.43),p(.55,.955,.192),.254,.184)
 plate(haunch,lime,p(.77,.564,.636),p(.916,.564,.636),.108,.185,(0,1,0))
 plate(haunch,gold,p(.822,.39,.841),p(.947,.39,.862),.157,.16,(0,1,0))
 plate('Spine',lime,p(.54,-.122,.887),p(.701,-.122,.905),.136,.135,(0,1,0))
 for g,x,y,L,w in [(paw,.411,-.713,.55,.212),(hind,.55,.829,.842,.231)]:
  loft(g,cream,[(s*x,y-L*t,.17,w*r,.184*r) for t,r in [(-.116,.53),(.08,.91),(.44,1),(.76,.97),(.922,.79),(1,.4)]],n=12,e=.71)
  for offset in [-.07,.07]:
   loft(g,'dba863',[(s*x+offset,y-L*t,z, .004,.004) for t,z in [(.936,.282),(.965,.264),(1.004,.22),(1.001,.142)]],n=6)
  ids=groups[g]
  low=min(verts[i].z for i in ids)
  for i in ids:verts[i].z-=low
loft(H,'3b2020',[(0,-1.928,1.431,.022,.027),(0,-1.933,1.519,.128,.068),(0,-1.915,1.572,.117,.05),(0,-1.91,1.583,.073,.035)],n=12)
form(H,'4b2722',(0,-1.944,1.445),(0,-1.942,1.354),.008,n=6)

pad('Jaw','8e3139',(0,-1.524,1.299),(0,-1.84,1.319),.136,.028)
pad('Jaw','f27773',(0,-1.67,1.309),(0,-1.918,1.362),.116,.045)
lining=len(verts)
loft('Jaw','642029',[(0,-1.752,1.297,.105,.079),(0,-1.73,1.306,.162,.118),(0,-1.759,1.335,.261,.14),(0,-1.74,1.372,.164,.074)],n=16,e=.61)
pad('Tail',deep,(0,.943,.76),(0,1.592,1.013),.362,.316)
pad('Tail','98c625',(0,1.34,.9),(0,1.533,1.16),.263,.209)
B=V((0,1.367,1.338))
normal=V((-.49,-.06,.868)).normalized()
for j in range(8):
 t=j*pi/4
 u=V((cos(t),sin(t),(.49*cos(t)+.06*sin(t))/.868)).normalized()
 loft('Blossom','ff5788' if j%2 else 'ff79a1',[(*(B+u*r+normal*z),w,h) for r,z,w,h in [(.05,-.07,.072,.06),(.215,.006,.157,.084),(.416,.095,.178,.086),(.539,.187,.124,.069),(.638,.234,.039,.032)]],axis=normal.cross(u),n=10,e=.78)
pad('Blossom','ffcd35',B-normal*.079,B+normal*.234,.196,.197)
# Move the complete head together, including hinges and sockets.
shift=vec((0,-.106,.078))
for name in [H,'Jaw','Eye.L','Eye.R','Ear.L','Ear.R']:
 bone_data=arm.data.edit_bones[name]
 bone_data.head+=shift
 bone_data.tail+=shift
 for i in groups[name]:verts[i]+=shift
b.ops.object.mode_set(mode='OBJECT')
mesh=b.data.meshes.new('Cactus • faceted coat')
mesh.from_pydata(verts,[],faces)
obj=add(b.data.objects.new('Cactuskip.Coat',mesh))
mesh.uv_layers.new().data.foreach_set('uv',np.float32(uv).flatten())
assert len(tiles)<=100 and len(uv)==len(mesh.loops)
for name,ids in groups.items():obj.vertex_groups.new(name=name).add(ids,1,'REPLACE')
obj.parent=arm
active(obj)
for i in range(jawStart,jawStart+224):
 x,y,z=(verts[i]-shift)/k
 w=min(1,max(0,(abs(x)-.13)/.194, (y+1.73)/.40))
 obj.vertex_groups[H].add([i],w,'REPLACE')
 obj.vertex_groups['Jaw'].add([i],1-w,'REPLACE')
for i in range(lining,lining+64):
 w=max(0,min(1,(verts[i].z/k-1.362)/.057))
 obj.vertex_groups[H].add([i],w,'REPLACE')
 obj.vertex_groups['Jaw'].add([i],1-w,'REPLACE')
for f in mesh.polygons:f.use_smooth=True
mod=obj.modifiers.new('Glints','BEVEL')
mod.width=.0014;mod.segments=1;mod.limit_method='ANGLE';mod.angle_limit=.67;mod.use_clamp_overlap=False
mod=obj.modifiers.new('Planes','WEIGHTED_NORMAL')
mod.weight=9
obj.modifiers.new('Rig','ARMATURE').object=arm
mat=b.data.materials.new('Cactus • leaf and bloom')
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
 fade=1+.082*np.sin(yy*2*pi)+.05*np.cos(xx*7-2.8)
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
S.world=b.data.worlds.new('Day');S.world.color=(.264,.275,.309)
def aim(o,target):
 o.rotation_euler=(vec(target)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,col in [((-4,-4,8),35,(1,.85,.71)),((5,-3,4),19,(.8,.89,1)),((0,4,6),42,(1,.89,.75))]:
 l=add(b.data.objects.new('Softbox',b.data.lights.new('Area','AREA')))
 l.location=vec(pos);l.data.energy=power*.365;l.data.size=1.1;l.data.color=col;aim(l,(0,0,1))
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
P=arm.pose.bones
for p in P:p.rotation_mode='XYZ'
arm['JawOpen']=0.
arm.id_properties_ui('JawOpen').update(min=0,max=1,description='Closed to happy call')
dr=P['Jaw'].driver_add('rotation_euler',0).driver
var=dr.variables.new();var.name='opening';var.targets[0].id=arm;var.targets[0].data_path='["JawOpen"]'
dr.expression='opening*0.29'
def show(v):
 arm['JawOpen']=v;arm.update_tag();b.context.view_layer.update()
def key(frame,opening=0):
 show(opening)
 arm.keyframe_insert(data_path='["JawOpen"]',frame=frame)
 for p in P:
  if p.name!='Jaw':
   for prop in ('location','rotation_euler','scale'):p.keyframe_insert(prop,frame=frame,group=p.name)
def reset():
 for p in P:
  if p.name!='Jaw':p.matrix_basis=Matrix.Identity(4)
S.render.fps=24
S.frame_end=81
for f,rise,hop in [(8,0,0),(12,0,0),(16,0,0),(24,0,0),(33,0,0),(40,0,0),(44,.805,.5),(48,.932,1),(52,.805,.5),(56,0,0),(64,0,0),(72,0,0),(81,0,0)]:
 reset()
 P['Body'].location.z=rise*k
 P['Body'].rotation_euler.x=-.065*hop
 P['Head'].scale=(1.046,)*3
 P['Head'].rotation_euler.x={8:-.08,12:-.105,33:.18,64:-.13,72:.08}.get(f,0)
 for side,x in [('.L',1),('.R',-1)]:
  P['Fore'+side].rotation_euler.x=-.781*hop
  P['Wrist'+side].rotation_euler.x=.37*hop
  P['Paw'+side].rotation_euler.x=.87*hop
  P['Thigh'+side].rotation_euler.x=.06*hop
  P['Hock'+side].rotation_euler.x=-.09*hop
  P['HindPaw'+side].rotation_euler.x=2.39*hop
  P['Ear'+side].rotation_euler.x=-.24 if f==33 else .115*sin(f*.4) if f not in (48,81) else 0
  P['Eye'+side].scale.z=.075 if f==24 else 1
 P['Blossom'].rotation_euler.x=-.12*(1-hop)
 P['Blossom'].rotation_euler.z=-.41*(1-hop)
 key(f,{12:1,64:.66}.get(f,0))
for name,f in [('Rest',1),('Smile',12),('Blink',24),('Guard',33),('Bound',48),('Call',64),('Recoil',72)]:S.timeline_markers.new(name,frame=f)
if 'draft' in sys.argv:
 S.cycles.samples=3
 for n,a,f in [('Hero',-48,48),('Side',-90,48),('Front',0,48),('Rest',-43,1),('Open',-18,12)]:
  S.frame_set(f)
  render(n,a,6,360,2.12 if n=='Open' else 4.45,(0,-1.21,1.54) if n=='Open' else (0,-.05,2.04 if f==48 else 1.51))
 sys.exit()
# Check the sole trajectories before applying the presentation modifiers.
for frame in range(1,82):
 S.frame_set(frame)
 feet=[]
 for name,ids in groups.items():
  if 'Paw' in name:
   t=P[name].matrix@P[name].bone.matrix_local.inverted()
   feet.append(min((t@verts[i]).z for i in ids))
 assert min(feet)>-.002,(frame,feet)
 if not 40<frame<56:assert max(feet)<.002,(frame,feet)
for frame,angle in [(12,.29),(1,0)]:
 S.frame_set(frame)
 assert abs(P['Jaw'].rotation_euler.x-angle)<.001
for n,p,parent in [('Horns',(0,-.85,2.12),'Head'),('Back',(0,.25,1.38),'Spine'),('Accessories',(0,-1.32,1.45),'Neck')]:
 o=add(b.data.objects.new(n,None));o.empty_display_size=.012
 o.parent=arm;o.parent_type='BONE';o.parent_bone=parent
 b.context.view_layer.update();o.matrix_world=Matrix.Translation(vec(p))
size=list(obj.dimensions)
hierarchy={p.name:p.parent.name if p.parent else None for p in arm.data.bones}
assert all(abs(sum(g.weight for g in v.groups)-1)<.001 for v in mesh.vertices)
assert all(0<=c<=1 for t in mesh.uv_layers.active.data for c in t.uv)
cam.location=vec((0,.24,1.94))+V((-.61,-.78,.13))*4
aim(cam,(0,.24,1.94));cam.data.ortho_scale=4.45*k
S.render.resolution_x=S.render.resolution_y=900
S.render.resolution_percentage=100
S.cycles.samples=32
b.context.preferences.filepaths.save_version=0
active(arm)
b.ops.wm.save_as_mainfile(filepath=str(D/'Cactuskip.blend'))
active(obj)
for key in ['BEVEL','WEIGHTED_NORMAL']:
 m=next(i for i in obj.modifiers if i.type==key)
 b.ops.object.modifier_apply(modifier=m.name)
arm.select_set(True)
file=str(D/'export/Cactuskip.glb')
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
Path('qa/checks.txt').write_text(f'Blender {b.app.version_string} | Cactuskip 9 | XYZ metres {size} | {len(hierarchy)} bones | {tri} triangles | GLB hierarchy, UVs, material, bounds and animation checked. Ground clearance sampled 1-81.\n')
b.ops.wm.open_mainfile(filepath=str(D/'Cactuskip.blend'))
S=b.context.scene;cam=S.camera
assert all(im.packed_file for im in b.data.images if im.source=='FILE')
arm=b.data.objects['Cactuskip'];obj=b.data.objects['Cactuskip.Coat']
for n,a,e,f in [('Hero',-52,8,48),('Front',0,4,48),('Side',-90,3,48),('RearAngle',-133,8,48),('Back',180,5,48),('Top',0,69,48),('Rest',-40,6,1),('Guard',-32,8,33),('Stride',-70,9,45),('Icon',-41,29,48)]:
 S.frame_set(f)
 render(n,a,e,896 if n=='Hero' else 144 if n=='Icon' else 492,5.16 if n=="Icon" else 4.56 if f==48 else 4.72,(0,-.08,2.169 if f==48 else 1.83))
for f,n in [(1,'Closed'),(12,'Open')]:
 S.frame_set(f);render(n,-15,1,480,2.4,(0,-1,1.57))
S.frame_set(1)
half=[(0,1.8),(.075,1.78),(.098,1.69),(.08,1.59),(.055,1.56),(.212,1.5),(.26,1.43),(.34,.86),(.278,.82),(.184,1.26),(.146,1.13),(.19,.92),(.162,.13),(.202,0),(.06,0),(.026,.79),(0,.82)]
profile=half+[(-x,z) for x,z in half[-2:0:-1]]
mesh=b.data.meshes.new('Temporary human')
mesh.from_pydata([(x-.61,0,z) for x,z in profile],[],[list(reversed(range(len(profile))))])
human=b.data.objects.new('1.80 m',mesh)
S.collection.objects.link(human)
b.context.view_layer.update()
assert abs(human.dimensions.z-1.8)<.001 and .44<obj.dimensions.z<.63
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
ref=Image.open('../../concepts/Cactuskip-Turnaround.png')
sheet([ref.crop((512*i,104,512*i+512,482)) for i in range(3)]+names[:3],3,'Comparison')
