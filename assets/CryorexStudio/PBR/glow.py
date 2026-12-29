from pathlib import Path
import bpy as b,sys,numpy as np
from mathutils import Vector as V
out=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(out/'Scaled.blend'))
sc=b.context.scene;rig=sc.objects['Cryorex'];cam=sc.camera;floor=sc.objects['Studio floor'];S=.321
for o in list(rig.children):
 if o.name.startswith(('Ankle glint','Shoulder current','Femoral light','Tail current')):b.data.objects.remove(o,do_unlink=True)
size=2048
mask=np.zeros((size,size,4),dtype='f');mask[:,:,3]=1
def field(name,i,x0,z0,w,paths):
 o=b.data.objects[name]
 layer=o.data.attributes.new('Fracture','FLOAT_VECTOR','POINT')
 def uv(x,z):return ((x-x0)/w+i%2,(z-z0)/w+i//2)
 for v,p in zip(o.data.vertices,layer.data):
  x,y,z=v.co/S
  u,t=uv(x,z)
  p.vector=(u*.5,t*.5,0)
 for radius,ps in paths:
  for j,(a,c) in enumerate(zip(ps,ps[1:])):
   x,y=np.array(uv(*a))*size/2;dx,dy=np.array(uv(*c))*size/2-(x,y)
   r=radius*size/(2*w)
   pad=r*7
   x1,x2=max(0,int(x+min(0,dx)-pad)),min(size,int(x+max(0,dx)+pad))
   y1,y2=max(0,int(y+min(0,dy)-pad)),min(size,int(y+max(0,dy)+pad))
   yy,xx=np.mgrid[y1:y2,x1:x2];xx=xx-x;yy=yy-y
   f=np.clip((xx*dx+yy*dy)/(dx*dx+dy*dy),0,1)
   width=r*np.maximum(.11,np.minimum(1.,np.minimum((j+f)*1.4,(len(ps)-1-j-f)*.73)))
   d=np.hypot(xx-f*dx,yy-f*dy)/width
   region=mask[y1:y2,x1:x2,:3]
   np.maximum(region,np.stack([np.exp(-d*d*1.9),np.exp(-d*d*.39),np.exp(-d*d*.058)],-1),out=region)
field('Core',0,-1.49,.55,3.24,[
 (.026,[(.95,3.47),(.855,3.17),(.929,3.02),(.907,2.87),(.79,2.81),(.74,2.73),(.568,2.68),(.529,2.555),(.555,2.44),(.476,2.35),(.505,2.202),(.422,2.111)]),
 (.014,[(.916,2.891),(.827,2.933),(.718,2.879),(.602,2.912)]),
 (.012,[(.562,2.672),(.443,2.62),(.394,2.527),(.285,2.479)]),
 (.012,[(.547,2.459),(.654,2.402),(.718,2.245)]),
 (.013,[(.754,2.735),(.826,2.633),(.958,2.604)])])
field('Hook',1,-3.66,-.12,3.72,[
 (.025,[(-.703,1.823),(-1.166,1.68),(-1.418,1.594),(-1.555,1.631),(-1.694,1.522),(-1.94,1.471),(-2.115,1.495),(-2.295,1.354),(-2.54,1.281),(-2.72,1.172),(-2.864,1.174),(-3.058,1.04),(-3.136,.915),(-3.213,.856),(-3.214,.692),(-3.12,.562)]),
 (.012,[(-1.69,1.53),(-1.773,1.68),(-1.936,1.731)]),
 (.014,[(-2.3,1.36),(-2.252,1.271),(-2.306,1.136)]),
 (.009,[(-2.71,1.174),(-2.801,1.276),(-2.94,1.324)])])
for i,n in enumerate(['Haunch','Haunch.001']):
 k=.35 if i==0 else -.35
 x=k-.055
 field(n,2+i,-1.54,.06,2.79,[(.026,[(.177,2.222),(.212,2.08),(.184,1.955),(.141,1.863),(x*.65,1.74),(x*.69,1.62),(x,1.508),(x+.014,1.364)]),(.013,[(x*.65,1.74),(x*.65-.135,1.804),(x*.65-.219,1.762),(x*.65-.31,1.804)])])
for i,n in enumerate(['Heel','Heel.001']):
 o=b.data.objects[n]
 layer=o.data.attributes.new('Fracture','FLOAT_VECTOR','POINT')
 for v,p in zip(o.data.vertices,layer.data):
  x,y,z=v.co/S
  p.vector=(.15+(abs(y)-1.33)*.076,.058+z*.132,0)
 yy,xx=np.mgrid[0:285,0:430]
 t=(xx/size-.15)/.035
 d=np.abs(yy/size-.114+.012*np.abs(t)+.003*np.sin(7*t))/(.0019*np.maximum(.075,1-t*t))
 region=mask[:285,:430,:3]
 np.maximum(region,np.stack([np.exp(-d*d*1.9),np.exp(-d*d*.39),np.exp(-d*d*.058)],-1),out=region)
im=b.data.images.new('Glacial faults',size,size,alpha=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(mask.ravel());im.update();im.pack()
for name in ['Ocean','Shale']:
 nt=b.data.materials[name].node_tree;bs=nt.nodes['Principled BSDF'];link=nt.links.new
 def add(t,x,y):
  n=nt.nodes.new('ShaderNode'+t);n.location=(x,y);return n
 at=add('Attribute',-1240,-1540);at.attribute_name='Fracture'
 tex=add('TexImage',-944,-1540);tex.image=im;tex.extension='CLIP';link(at.outputs['Vector'],tex.inputs[0])
 sep=add('SeparateColor',-599,-1540);link(tex.outputs[0],sep.inputs[0])
 col=add('MixRGB',-335,-1420);col.inputs[1].default_value=(.001,.06,1,1);col.inputs[2].default_value=(.02,.79,1,1);link(sep.outputs[1],col.inputs[0])
 line=add('MixRGB',-96,-1420);line.inputs[2].default_value=(.293,1,1,1);link(sep.outputs[0],line.inputs[0]);link(col.outputs[0],line.inputs[1])
 link(line.outputs[0],bs.inputs['Emission Color'])
 strength=add('Math',-290,-1710);strength.operation='MULTIPLY';strength.inputs[1].default_value=.81;link(sep.outputs[2],strength.inputs[0])
 power=add('Math',-73,-1710);power.operation='MULTIPLY_ADD';power.inputs[1].default_value=2.83;link(sep.outputs[1],power.inputs[0]);link(strength.outputs[0],power.inputs[2]);link(power.outputs[0],bs.inputs['Emission Strength'])
 bump=add('Bump',182,-1280);bump.invert=True;bump.inputs['Strength'].default_value=.63;bump.inputs['Distance'].default_value=.003
 link(bs.inputs['Normal'].links[0].from_socket,bump.inputs['Normal']);link(sep.outputs[1],bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
 mix=add('MixRGB',246,866);link(bs.inputs[0].links[0].from_socket,mix.inputs[1]);link(sep.outputs[1],mix.inputs[0]);link(line.outputs[0],mix.inputs[2]);link(mix.outputs[0],bs.inputs[0])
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
if '--quick' not in sys.argv:render('Detail',34,(10,-26,2),3.1,(.17,0,2.32),(840,560))
render('Reference',34,hero,7.3,center,(640,480))
if '--quick' in sys.argv:sys.exit()
human=next(c for c in b.data.collections if c.name.startswith('Scale guide'))
for name,f,v,w,t in [('Neutral',1,hero,7.7,center),('Front',34,(25,0,1),6.59,(0,0,2.112)),('Side',34,(0,-25,1),8.2,center),('Rear',1,(-25,0,1),6.59,(0,0,2.112)),('Face',1,(19,-22,2),3.88,(1.86,0,3.54)),('Open',34,(17,-24,1),3.99,(1.8,0,3.42)),('Combat',12,(19,-19,2),7.36,center),('Icon',34,hero,7.3,center),('Top',1,(0,-.001,28),8.9,center),('QuarterRear',1,(-19,-22,5),8.6,center),('Stride',71,hero,7.7,center),('Scale',1,(0,-24,1),11.8,(-1.2,0,2.77))]:
 if name=='Scale':human.hide_viewport=False;human.hide_render=False
 render(name,f,v,w,t,(144,108) if name=='Icon' else (600,450))
