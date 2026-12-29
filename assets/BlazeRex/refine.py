from pathlib import Path
import bpy as b,math,sys,os
from mathutils import Vector as V
D=Path(__file__).resolve().parent/'Rev'
b.ops.wm.open_mainfile(filepath=str(D.parent.parent/'BlazeRexStudio/BlazeRex.blend'))
s=b.context.scene
b.context.preferences.filepaths.save_version=0
pr=b.context.preferences.addons['cycles'].preferences
pr.compute_device_type='CUDA'
pr.get_devices()
for dev in pr.devices:dev.use=dev.type=='CUDA'
s.cycles.device='GPU' if any(d.use for d in pr.devices) else 'CPU'
s.cycles.use_adaptive_sampling=True
s.cycles.denoiser='OPTIX';s.cycles.adaptive_threshold=.052;s.cycles.adaptive_min_samples=8
s.cycles.max_bounces=6
s.cycles.diffuse_bounces=3
s.frame_set(34)
S=.348
C={}
for name in 'References Body Head Mouth Eyes Armor Crystals Arms Legs Tail StudioLighting Cameras RenderSetup'.split():
 c=C[name]=b.data.collections.new('BR_'+name);s.collection.children.link(c)
for key,uuid in zip(['Sheet','Art'],['428c58f1-c6ce-4798-b547-9f2de851937e','0b701eb2-e32a-401c-b769-c051f583a804']):
 im=b.data.images.load(str(Path(os.environ['TEMP'])/('codex-clipboard-'+uuid+'.png')));im.pack()
 ob=b.data.objects.new(key,None);ob.empty_display_type='IMAGE';ob.data=im;ob.empty_display_size=3;ob.rotation_euler=(math.pi/2,0,math.pi);ob.location=(0,-1,.6);C['References'].objects.link(ob)
C['References'].hide_viewport=True
parts=[]
for o in list(s.objects):
 n=o.name.split('.')[0]
 if n in ('Height reference','Sheet','Art'):continue
 k=next((k for k,names in dict(Head='Cranium|Maxilla|Naris|Temporal fin|Lip ridge',Mouth='Chin|Palate|Lower gum|Tongue|Pharynx|Dentary|Fang|Hinge',Eyes='Eye recess|Sun eye|Pupil|Gleam|Brow ridge',Armor='Knee shield|Garnet|Pauldron|Coral rivet|Neck scute|Flank barb',Crystals='Heartfire|Shard|Spark',Arms='Forearm|Sickle',Legs='Heel|Toe|Haunch|Ankle vent',Tail='Caudal shield',StudioLighting='Area',Cameras='Camera',RenderSetup='Studio floor').items() if n in names.split('|')),'Body')
 for c in list(o.users_collection):c.objects.unlink(o)
 C[k].objects.link(o)
 if o.type!='MESH' or n=='Studio floor':continue
 parts.append(o)
 for m in o.modifiers:
  if m.type=='BEVEL':
   m.segments=4;m.width*=1.22 if k!='Crystals' else .8
   m.harden_normals=True
  if m.type=='WEIGHTED_NORMAL':m.weight=33
 for f in o.data.polygons:f.use_smooth=k!='Crystals'
 for v in o.data.vertices:
  x,y,z=v.co/S;sign=1 if y>0 else -1
  if k in ('Head','Eyes','Mouth') or n=='Spark':
   x=1.55+(x-1.55)*1.095;y*=1.05
   if n=='Hinge':y*=.90;z+=.055*(x-1.65)
   if n=='Chin':y*=1.08;z=2.41+(z-2.41)*1.1
   if k=='Eyes':
    y-=sign*.12;x+=.123
   if n=='Brow ridge':z-=.043
   if n=='Gleam':z-=.055;x-=.022;y+=sign*.083
   if n=='Eye recess':y-=sign*.018
   if n=='Tongue':z+=.035
  if n in ('Knee shield','Haunch'):
   x=-.65+(x+.65)*1.075;y+=sign*.026
  if n=='Garnet':y+=sign*.05
  if n in ('Pauldron','Coral rivet'):
   yy=abs(y)-.91;zz=z-1.91
   y=sign*(.91+yy*.91-zz*.36)
   z=1.91+zz*.99+yy*.36
   x=.6+1.09*(x-.6)
  if n=='Haunch':x+=.19*max(0,1-z/.72);y-=sign*.04*max(0,1-z)
  if n=='Ankle vent':x+=.093;y+=sign*.06;x=-1+(x+1)*1.06
  if n in ('Sickle','Forearm'):z+=.195*max(0,min(1,(1.67-z)/.54))
  if n=='Toe':z*=1.135;x+=.06*max(0,1-z/.32)
  if n in ('Forearm','Sickle'):y-=sign*.19*min(1,max(0,(x-.45)*2))
  if k=='Crystals' and n!='Spark':
   z+=max(0,z-2.42)*.073
   if n=='Shard':y*=1.09
  v.co=V((x,y,z))*S
 o.data.update()
assert len(parts)==107
def save(file):b.ops.wm.save_as_mainfile(filepath=str(D/(file+'.blend')))
save('01_Forms')
views=dict(Hero=(10,25,2),Front=(25,0,1),Side=(0,25,1),Back=(-25,0,1),Top=(0,.001,25),FrontThreeQuarter=(18,25,2),RearThreeQuarter=(-18,25,4))
cams={}
b.context.view_layer.update()
dg=b.context.evaluated_depsgraph_get()
points=[o.matrix_world@v.co for ob in parts for o in [ob.evaluated_get(dg)] for v in o.data.vertices]
for key,pos in views.items():
 cam=s.camera if key=='Hero' else s.camera.copy()
 if key!='Hero':cam.data=s.camera.data.copy();C['Cameras'].objects.link(cam)
 cams[key]=cam;cam.name='BR_CAM_'+key
 q=(-V(pos)).to_track_quat('-Z','Y');cam.rotation_euler=q.to_euler()
 local=[q.inverted()@p for p in points]
 x,y,z=zip(*local)
 cam.location=q@V(((min(x)+max(x))/2,(min(y)+max(y))/2,9))
 cam.data.ortho_scale=max(max(x)-min(x),(max(y)-min(y))*4/3)*1.12
def render(key,size=640,samples=5,view='Hero'):
 s.camera=cams[view];s.render.resolution_x=size;s.render.resolution_y=size*3//4;s.render.resolution_percentage=100;s.cycles.samples=samples
 s.render.filepath=str(D/('BlazeRex_'+key+'.png'));b.ops.render.render(write_still=True)
if 'forms' in sys.argv:
 render('Forms');render('Profile',view='Side');sys.exit()


def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
def node(t,x,y):
 a=nt.nodes.new('ShaderNode'+t);a.location=(x,y);return a
def ramp(src,cols):
 r=node('ValToRGB',-720,470);link(src,r.inputs[0]);r.color_ramp.elements.remove(r.color_ramp.elements[1])
 for i,(u,h) in enumerate(cols):
  el=r.color_ramp.elements.new(u) if i else r.color_ramp.elements[0];el.position=u;el.color=rgb(h)
 return r.outputs[0]
for n,name,a,h,r in [
('Wine basalt','VolcanicArmor','501D36','A84868',.43),('Aubergine','Basalt','38142A','79314D',.5),('Cranberry','Ridge','68203A','B94A63',.43),('Horn','Claws','83503B','3D201E',.32),('Enamel','Teeth','FFF4DA','D99D78',.35),('Ventral','Underbelly','9D441F','FFAB06',.48),('Coral','ArmorInsets','B52622','FF6946',.39),('Mandible','LowerJaw','B96643','FFC788',.42),('Gums','MouthInterior','6C1420','370719',.48),('Tongue','Tongue','871022','FC4C59',.32),('Iris','InfernoEyes','FF5C00','FFCD00',.24),('Solar glass','MoltenCrystal','FFDE09','FF5D00',.32)]:
 m=b.data.materials[n];m.name='BR_'+name;nt=m.node_tree;link=nt.links.new;p=nt.nodes['Principled BSDF'];p.location=(300,250)
 tc=node('TexCoord',-1180,450);sep=node('SeparateXYZ',-950,450);link(tc.outputs['Generated'],sep.inputs[0])
 col=ramp(sep.outputs[0 if n=='Tongue' else 2],[(0,a),(.28,'FFE300'),(.58,'FFAC00'),(1,h)] if n=='Solar glass' else [(0,a),(1,h)])
 if n=='Iris':
  dist=node('VectorMath',-950,780);dist.operation='DISTANCE';dist.inputs[1].default_value=(.5,.5,.5);link(tc.outputs['Generated'],dist.inputs[0]);col=ramp(dist.outputs[1],[(.28,h),(.7,a)])
 if n=='Solar glass':
  geom=node('NewGeometry',-800,820);dot=node('VectorMath',-550,820);dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.58,0,.63);link(geom.outputs['True Normal'],dot.inputs[0])
  mix=node('MixRGB',-200,580);mix.blend_type='MULTIPLY';link(dot.outputs[1],mix.inputs[0]);link(col,mix.inputs[1]);mix.inputs[2].default_value=(1,.38,.19,1);col=mix.outputs[0]
 if n in ['Iris','Solar glass','Ventral']:
  link(col,p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value={'Iris':1.45,'Solar glass':1.05,'Ventral':.16}[n]
 if n in ['Wine basalt','Aubergine','Cranberry','Mandible','Horn','Ventral']:
  ao=node('AmbientOcclusion',-339,430);ao.inputs['Distance'].default_value=.078;ao.samples=4;link(col,ao.inputs['Color']);mix=node('MixRGB',20,490);mix.inputs[0].default_value=.54;link(col,mix.inputs[1]);link(ao.outputs[0],mix.inputs[2]);col=mix.outputs[0]
 link(col,p.inputs['Base Color'])
 for u in nt.nodes:
  if u.type=='MAP_RANGE':u.inputs[3].default_value=r-.063;u.inputs[4].default_value=r+.063
  if u.type=='BUMP':u.inputs['Strength'].default_value=.029
 p.inputs['Roughness'].default_value=r;p.inputs['IOR'].default_value=1.46
 if n=='Tongue':p.inputs['Subsurface Weight'].default_value=.065;p.inputs['Subsurface Scale'].default_value=.009
 if n in ('Wine basalt','Solar glass','Coral'):
  ed=m.copy();ed.name=m.name+'_Edge';t=ed.node_tree;pin=t.nodes['Principled BSDF'].inputs['Base Color'];mix=t.nodes.new('ShaderNodeMixRGB');mix.location=(120,750);mix.inputs[0].default_value=.18 if n!='Solar glass' else .43;mix.inputs[2].default_value=rgb('FFEB61' if n=='Solar glass' else 'F88975' if n=='Coral' else 'E46D89');t.links.new(pin.links[0].from_socket,mix.inputs[1]);t.links.new(mix.outputs[0],pin)
  for o in parts:
   if len(o.data.materials)==1 and o.active_material==m and 'Rolled edges' in o.modifiers:
    o.data.materials.append(ed);o.modifiers['Rolled edges'].material=len(o.data.materials)-1
s.world.color=(.39,.39,.54)
for ob,loc,power,size,color in zip(C['StudioLighting'].objects,[(5,4,8),(-5,5,4),(0,0,10),(-3,-4,6)],[121,44,63,164],[1.65,2.1,2,.99],[(1,.91,.87),(.78,.81,1),(1,.91,.99),(1,.78,.64)]):
 ob.location=V(loc)*S;ob.rotation_euler=(V((0,0,.7))-ob.location).to_track_quat('-Z','Y').to_euler();ob.data.energy=power;ob.data.size=size;ob.data.color=color
s.view_settings.exposure=-1.08
save('02_Look')
if 'recheck' in sys.argv:
 render('Check',660,6);render('Film',560,6,'Front');sys.exit()
s.render.use_persistent_data=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_depth='16'
s.cycles.samples=128
s.render.resolution_x=2560;s.render.resolution_y=1920
s.camera=cams['Hero'];s.render.filepath='//BlazeRex_Hero.png'
save('BlazeRex_Master')
for key in views:
 render(key,2560 if key=='Hero' else 2048,128,key)
clay=b.data.materials.new('Stone');clay.use_nodes=True;clay.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.51,.46,.44,1)
for o in parts:
 for slot in o.material_slots:slot.material=clay
render('Clay',2048,32)
ink=b.data.materials.new('Ink');ink.diffuse_color=(.008,.01,.025,1)
for o in parts:
 o.data.materials.clear();o.data.materials.append(clay);o.data.materials.append(ink)
 for m in list(o.modifiers):
  if m.type in ['BEVEL','WEIGHTED_NORMAL']:o.modifiers.remove(m)
 w=o.modifiers.new('Cage','WIREFRAME');w.thickness=.002;w.use_replace=False;w.material_offset=1;w.use_even_offset=False;w.offset=1
render('Wireframe',2048,16)





