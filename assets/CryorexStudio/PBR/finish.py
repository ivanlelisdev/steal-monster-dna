from pathlib import Path
import bpy as b, sys
from mathutils import Vector as V
out=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(out.parent/'Cryorex.blend'))
sc=b.context.scene;cam=sc.camera;floor=sc.objects['Studio floor'];rig=sc.objects['Cryorex'];S=.321
def rgb(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def node(t,x,y):
 a=nt.nodes.new('ShaderNode'+t);a.location=(x,y);return a
def ramp(sock,stops,x,y):
 n=node('ValToRGB',x,y);link(sock,n.inputs[0]);r=n.color_ramp
 r.elements.remove(r.elements[1])
 for i,(p,c) in enumerate(stops):
  e=r.elements.new(p) if i else r.elements[0];e.position=p;e.color=rgb(c)
 return n.outputs[0]
def mix(a,c,t,mode,x,y):
 n=node('MixRGB',x,y);n.blend_type=mode;link(a,n.inputs[1])
 if isinstance(c,str):n.inputs[2].default_value=rgb(c)
 else:link(c,n.inputs[2])
 if isinstance(t,float):n.inputs[0].default_value=t
 else:link(t,n.inputs[0])
 return n.outputs[0]
rim=b.data.materials['Shale'].copy();rim.name='Cobalt'
# Smooth the organic transitions and preserve hard planes on the plates.
for o in rig.children:
 if o.name.startswith(('Haunch','Talon','Forelimb','Toe','Saber','Hook','Chin','Gorget','Core','Knuckle','Tongue','Maxilla','Fang','Dentary')):
  for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 if o.name.startswith(('Lip ridge','Temporal','Brow','Cranium','Maxilla')):
  o.data.materials.append(b.data.materials['Cobalt'])
  o.modifiers['Rolled edges'].material=len(o.data.materials)-1
# Inset shadow at the lower lip of each throat scale
for o in rig.children:
 if o.name.startswith('Gorget'):
  o.data.materials.append(b.data.materials['Ocean'])
  for f in o.data.polygons:
   if f.normal.z<-.68:f.material_index=1
  o.modifiers['Rolled edges'].width=.005
styles={'Shale':('151938','414780',.325),'Ocean':('080D28','252F67',.39),'Cobalt':('293359','575F98',.295),'Ventral':('485D87','7997CF',.493),'Mandible':('4B608B','B1D3FF',.365),'Horn':('BE9276','FFF1D9',.28),'Enamel':('DBAA85','FFF7DE',.245),'Tongue':('780F26','F04A66',.315),'Gums':('180819','520F24',.43)}
for name,(low,high,rough) in styles.items():
 nt=b.data.materials[name].node_tree;link=nt.links.new;bs=nt.nodes['Principled BSDF']
 for n in list(nt.nodes):
  if n.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):nt.nodes.remove(n)
 ivory=name in ('Horn','Enamel')
 tc=node('TexCoord',-1330,0)
 vec=node('VectorMath',-1110,0);vec.operation='MULTIPLY';link(tc.outputs['Object'],vec.inputs[0]);vec.inputs[1].default_value=(5,5,.56) if ivory else (1.1,1.65,3.6)
 noise=node('TexNoise',-885,0);noise.inputs['Scale'].default_value=22 if ivory else 9;noise.inputs['Detail'].default_value=3;link(vec.outputs[0],noise.inputs[0])
 color=ramp(noise.outputs[0],[(.13,low),(.75 if ivory else .89,high)],-640,0)
 geo=node('NewGeometry',-1100,425);dot=node('VectorMath',-885,425);dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.06,-.044,.49);link(geo.outputs['Normal'],dot.inputs[0])
 bias=node('Math',-670,440);bias.operation='ADD';bias.inputs[1].default_value=.31;link(dot.outputs['Value'],bias.inputs[0])
 color=mix(color,high,bias.outputs[0],'MIX',-355,425)
 ao=node('AmbientOcclusion',-545,777);ao.samples=6;ao.inputs['Distance'].default_value=.071
 link(mix(color,ao.outputs[0],.74,'MULTIPLY',-161,565),bs.inputs['Base Color'])
 v=node('MapRange',-366,-185);v.inputs[3].default_value=rough-.14;v.inputs[4].default_value=rough+.14;link(noise.outputs[0],v.inputs[0]);link(v.outputs[0],bs.inputs['Roughness'])
 bump=node('Bump',-170,-415);bump.inputs['Strength'].default_value=.14;bump.inputs['Distance'].default_value=.00064 if ivory else .0013;link(noise.outputs[0],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
 bs.inputs['Coat Weight'].default_value=.19 if ivory else .086
 bs.inputs['Coat Roughness'].default_value=rough
nt=b.data.materials['Glacier'].node_tree;link=nt.links.new;bs=nt.nodes['Principled BSDF']
gradient=next(n for n in nt.nodes if n.type=='VALTORGB')
gradient.location=(-675,370)
for e,c in zip(gradient.color_ramp.elements,['1568D7','00D8FD','8BFFFF']):e.color=rgb(c)
tc=node('TexCoord',-1300,-150);vor=node('TexVoronoi',-980,-150);vor.feature='DISTANCE_TO_EDGE';vor.inputs['Scale'].default_value=3.34;link(tc.outputs['Object'],vor.inputs['Vector'])
vein=ramp(vor.outputs[0],[(.001,'FFFFFF'),(.008,'040404')],-700,-165)
ice=mix(gradient.outputs[0],'C9FFFF',vein,'MIX',-333,375)
for n in ('Base Color','Emission Color'):link(ice,bs.inputs[n])
bs.inputs['Emission Strength'].default_value=.21;bs.inputs['Roughness'].default_value=.172;bs.inputs['IOR'].default_value=1.31
sc.world.color=(.45,.48,.64)
for o in sc.objects:
 if o.type=='LIGHT':o.data.size*=.74
sc.frame_set(1);sc.cycles.samples=6
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Cryorex.blend'))
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 floor.hide_render=False
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (720,540)
  sc.cycles.samples=8 if n=='Reference' else 3
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(18,-25,1);center=(-.25,0,2.176)
render('Reference',34,hero,7.3,center,(640,480))
if '--quick' in sys.argv:sys.exit()
human=next(c for c in b.data.collections if c.name.startswith('Scale guide'))
for name,f,v,w,t in [('Neutral',1,hero,7.7,center),('Front',34,(25,0,1),6.59,(0,0,2.112)),('Side',34,(0,-25,1),8.2,center),('Rear',1,(-25,0,1),6.59,(0,0,2.112)),('Face',1,(19,-22,2),3.88,(1.86,0,3.54)),('Open',34,(17,-24,1),3.99,(1.8,0,3.42)),('Combat',12,(19,-19,2),7.36,center),('Icon',34,hero,7.3,center),('Top',1,(0,-.001,28),8.9,center),('QuarterRear',1,(-19,-22,5),8.6,center),('Stride',71,hero,7.7,center),('Scale',1,(0,-24,1),11.8,(-1.2,0,2.77))]:
 if name=='Scale':human.hide_viewport=False;human.hide_render=False
 render(name,f,v,w,t,(144,108) if name=='Icon' else (600,450))
