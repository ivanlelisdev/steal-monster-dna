from pathlib import Path
import bpy as b,sys
from mathutils import Vector as V
out=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(out/'Joined.blend'))
sc=b.context.scene;rig=sc.objects['Cryorex'];cam=sc.camera;floor=sc.objects['Studio floor'];S=.321
for ob in rig.children:
 attr=ob.data.attributes.new('BindPosition','FLOAT_VECTOR','POINT')
 for p,v in zip(attr.data,ob.data.vertices):p.vector=v.co
for material in ('Ocean','Shale','Cobalt'):
 nt=b.data.materials[material].node_tree;link=nt.links.new;bs=nt.nodes['Principled BSDF']
 def node(kind,x,y):
  n=nt.nodes.new('ShaderNode'+kind);n.location=(x,y);return n
 coord=node('Attribute',-1580,-880);coord.attribute_name='BindPosition'
 scale=node('VectorMath',-1350,-880);scale.operation='MULTIPLY';scale.inputs[1].default_value=(.8,.99,1.25);link(coord.outputs['Vector'],scale.inputs[0])
 cell=node('TexVoronoi',-1110,-880);cell.feature='DISTANCE_TO_EDGE';cell.inputs['Scale'].default_value=19.5;cell.inputs['Randomness'].default_value=.69;link(scale.outputs[0],cell.inputs['Vector'])
 def stops(y,values):
  n=node('ValToRGB',-846,y);r=n.color_ramp;r.elements.remove(r.elements[1]);r.interpolation='EASE'
  for i,(p,val) in enumerate(values):
   e=r.elements.new(p) if i else r.elements[0];e.position=p;e.color=(val,val,val,1)
  link(cell.outputs[0],n.inputs[0]);return n.outputs[0]
 relief=stops(-890,[(0,0),(.021,.045),(.083,.64),(.22,.97),(.43,1)])
 mask=stops(-633,[(0,.19),(.032,.42),(.065,1.24),(.116,.89),(.32,1)])
 multiply=node('MixRGB',190,565);multiply.blend_type='MULTIPLY';multiply.inputs[0].default_value=.89
 link(bs.inputs['Base Color'].links[0].from_socket,multiply.inputs[1]);link(mask,multiply.inputs[2]);link(multiply.outputs[0],bs.inputs['Base Color'])
 bump=node('Bump',-309,-784);bump.inputs['Strength'].default_value=.49;bump.inputs['Distance'].default_value=.0032
 link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);link(relief,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
 rug=node('MixRGB',-315,-1059);rug.inputs[1].default_value=(.63,.63,.63,1);link(relief,rug.inputs[0]);link(bs.inputs['Roughness'].links[0].from_socket,rug.inputs[2]);link(rug.outputs[0],bs.inputs['Roughness'])
 bs.location=(488,200);nt.nodes['Material Output'].location=(837,200)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Cryorex.blend'))
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
def render(n,f,pos,w,t,dim=(680,510)):
 floor.hide_render=False
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover','Detail') else (720,540)
  sc.cycles.samples=6 if n=='Reference' else 2
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f);view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(18,-25,1);center=(-.25,0,2.176)
render('Detail',34,(10,-26,2),3.1,(.17,0,2.32),(840,560))
render('Reference',34,hero,7.3,center,(640,480))
if '--quick' in sys.argv:sys.exit()
human=next(c for c in b.data.collections if c.name.startswith('Scale guide'))
for name,f,v,w,t in [('Neutral',1,hero,7.7,center),('Front',34,(25,0,1),6.59,(0,0,2.112)),('Side',34,(0,-25,1),8.2,center),('Rear',1,(-25,0,1),6.59,(0,0,2.112)),('Face',1,(19,-22,2),3.88,(1.86,0,3.54)),('Open',34,(17,-24,1),3.99,(1.8,0,3.42)),('Combat',12,(19,-19,2),7.36,center),('Icon',34,hero,7.3,center),('Top',1,(0,-.001,28),8.9,center),('QuarterRear',1,(-19,-22,5),8.6,center),('Stride',71,hero,7.7,center),('Scale',1,(0,-24,1),11.8,(-1.2,0,2.77))]:
 if name=='Scale':human.hide_viewport=False;human.hide_render=False
 render(name,f,v,w,t,(144,108) if name=='Icon' else (600,450))
