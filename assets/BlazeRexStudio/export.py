import bpy as b
from pathlib import Path
import math
out=Path(__file__).resolve().parent
import sys
master='--master' in sys.argv
if master:out=out.parent/'BlazeRex'
b.ops.wm.open_mainfile(filepath=str(out/('BlazeRex_Master.blend' if master else 'BlazeRex.blend')))
assert b.app.background
s=b.context.scene;rig=s.objects['BlazeRex'];s.frame_set(1)
rig.data.pose_position='REST'
b.context.view_layer.update()
verts=[v.co.copy() for o in rig.children for v in o.evaluated_get(b.context.evaluated_depsgraph_get()).data.vertices]
size=[max(v[i] for v in verts)-min(v[i] for v in verts) for i in range(3)]
b.ops.object.select_all(action='DESELECT')
for o in rig.children:
 o.select_set(True);b.context.view_layer.objects.active=o
 for mod in list(o.modifiers):
  if mod.type=='BEVEL':mod.segments=1
  if mod.type!='ARMATURE':b.ops.object.modifier_apply(modifier=mod.name)
 # Keep the original object-local gradients when joining the 107 parts.
 bounds=[(min(v.co[i] for v in o.data.vertices),max(v.co[i] for v in o.data.vertices)) for i in range(3)]
 layer=o.data.attributes.new('PartUVZ','FLOAT_VECTOR','POINT')
 for a,v in zip(layer.data,o.data.vertices):
  a.vector=[(x-lo)/max(hi-lo,1e-7) for x,(lo,hi) in zip(v.co,bounds)]
for mat in b.data.materials:
 if not mat.use_nodes:continue
 nt=mat.node_tree
 for edge in list(nt.links):
  if edge.from_node.type=='TEX_COORD' and edge.from_socket.name=='Generated':
   attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='PartUVZ'
   nt.links.new(attr.outputs['Vector'],edge.to_socket)
b.ops.object.join()
o=b.context.object;o.name='BlazeRex armored body';o.data.name=o.name
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT')
b.ops.uv.smart_project(angle_limit=1.27,island_margin=.0025)
b.ops.uv.pack_islands(margin=.0025,margin_method='ADD',shape_method='AABB',rotate_method='CARDINAL')
b.ops.object.mode_set(mode='OBJECT')
m=o.modifiers.new('Triangles','TRIANGULATE');m.keep_custom_normals=True
b.ops.object.modifier_move_to_index(modifier=m.name,index=0)
b.ops.object.modifier_apply(modifier=m.name)
print('Packed',len(o.data.polygons),flush=True)
b.ops.object.vertex_group_normalize_all(lock_active=False)
assert all(v.groups and abs(sum(g.weight for g in v.groups)-1)<.001 for v in o.data.vertices)
s.cycles.device='CPU';s.cycles.samples=2;s.render.bake.use_clear=True
dest=out/'Delivery';dest.mkdir(exist_ok=True)
maps={}
for name,kind in [('Glow','EMIT'),('Color','DIFFUSE'),('Normal','NORMAL'),('Roughness','ROUGHNESS'),('Metallic','EMIT')]:
 for src in o.data.materials:
  bs=src.node_tree.nodes['Principled BSDF']
  if name=='Color':
   src['metal']=bs.inputs['Metallic'].default_value
   bs.inputs['Metallic'].default_value=0.
  if name=='Metallic':
   for edge in list(bs.inputs['Emission Color'].links):src.node_tree.links.remove(edge)
   bs.inputs['Emission Color'].default_value=(src['metal'],)*3+(1,)
   bs.inputs['Emission Strength'].default_value=1.
 im=b.data.images.new(name,1024,1024,alpha=False)
 if name not in ('Color','Glow'):im.colorspace_settings.name='Non-Color'
 maps[name]=im
 for mat in o.data.materials:
  nd=mat.node_tree.nodes;n=nd.new('ShaderNodeTexImage');n.image=im;nd.active=n
 b.ops.object.bake(type=kind,pass_filter={'COLOR'} if kind=='DIFFUSE' else set(),margin=2,margin_type='EXTEND')
 im.filepath_raw=str(dest/('BlazeRex_'+name+'.png'));im.file_format='PNG';im.save()
 print(name,flush=True)
mat=b.data.materials.new('BlazeRex atlas');mat.use_nodes=True;nt=mat.node_tree;p=nt.nodes['Principled BSDF']
for i,(name,im) in enumerate(maps.items()):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=im;n.location=(-560,340-330*i)
 value=n.outputs[0]
 if name=='Normal':
  normal=nt.nodes.new('ShaderNodeNormalMap');normal.location=(-220,-300);nt.links.new(value,normal.inputs['Color']);value=normal.outputs['Normal']
 nt.links.new(value,p.inputs[['Emission Color','Base Color','Normal','Roughness','Metallic'][i]])
p.inputs['Emission Strength'].default_value=1
o.data.materials.clear();o.data.materials.append(mat)
rig.data.pose_position='POSE';rig.select_set(True);b.context.view_layer.objects.active=rig
# Bake the driven jaw to local quaternion keys for portable playback.
jaw=rig.pose.bones['Jaw'];keys=[]
for f in range(1,122):
 s.frame_set(f);keys.append(jaw.matrix_basis.to_quaternion())
jaw.driver_remove('rotation_axis_angle',0);jaw.rotation_mode='QUATERNION'
for f,q in enumerate(keys,1):
 jaw.rotation_quaternion=q;jaw.keyframe_insert('rotation_quaternion',frame=f)
s.frame_set(1)
path=str(dest/'BlazeRex.glb')
b.ops.export_scene.gltf(filepath=path,use_selection=True,export_format='GLB',export_animation_mode='SCENE',export_force_sampling=True,export_tangents=True,export_yup=True)
count=len(o.data.polygons)
b.ops.wm.read_factory_settings(use_empty=True)
b.context.scene.render.fps=30
b.ops.import_scene.gltf(filepath=path)
s=b.context.scene;objs=[o for o in s.objects if o.type=='MESH' and o.parent and o.parent.type=='ARMATURE'];r=next(o for o in s.objects if o.type=='ARMATURE')
s.frame_set(1)
print('Reimport',len(objs),len(r.data.bones),len(objs[0].data.polygons),tuple(objs[0].dimensions),flush=True)
assert len(objs)==1 and len(r.data.bones)==24 and len(objs[0].data.polygons)==count
assert len([n for n in objs[0].active_material.node_tree.nodes if n.type=='TEX_IMAGE'])>=4
rotations=[]
for f in [1,25,61,121]:
 s.frame_set(f);rotations.append(r.pose.bones['Jaw'].matrix_basis.to_quaternion())
assert rotations[0].rotation_difference(rotations[1]).angle>.32
assert rotations[0].rotation_difference(rotations[-1]).angle<.01
print('Jaw OK')




assert all(abs(a-c)<.01 for a,c in zip(objs[0].dimensions,size))
assert set(b.name for b in r.data.bones)>= {'Jaw','Head','Brow.L','Root','Spine'}

from mathutils import Vector as V
s.world=b.data.worlds.new('Dome');s.world.color=(.93,.93,1.06)
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=True;s.render.film_transparent=True
s.view_settings.view_transform='Standard';s.view_settings.exposure=-1.08
center=V((-.24,0,1.8))*.348
for loc,energy in [((1,1.5,3),105),((-1,-1,3),132)]:
 b.ops.object.light_add(type='AREA',location=loc);l=b.context.object;l.data.energy=energy;l.data.size=1.53;l.rotation_euler=(center-l.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=center+V((12,26,2))*.348);s.camera=b.context.object;s.camera.rotation_euler=(center-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.type='ORTHO';s.camera.data.ortho_scale=2.95
s.render.resolution_x=600;s.render.resolution_y=450;s.render.resolution_percentage=100;s.render.filepath=str(out/'Portable.png')
b.ops.render.render(write_still=True)
