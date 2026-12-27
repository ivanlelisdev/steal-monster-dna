"""Build the separate cinematic Gorilla from the original modular sculpt, Blender 4.3."""
from pathlib import Path
import sys
import bpy
from mathutils import Vector

folder = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(folder / 'GiantGorilla.blend'))
scene = bpy.context.scene
objects = bpy.data.objects
root = objects['GiantGorilla']
head = objects['Head']
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 60
scene.render.use_file_extension = True
scene.render.image_settings.file_format = 'PNG'
scene.render.use_persistent_data = True
scene.render.resolution_percentage = int(sys.argv[1]) if len(sys.argv)>1 else 100
scene.cycles.samples = 5 if scene.render.resolution_percentage < 100 else 12
scene.cycles.use_denoising = True
bpy.context.preferences.filepaths.save_version = 0

# One animatable channel drives both the rigid lower jaw and the flexible lip seal.
jaw = bpy.data.objects.new('Jaw', None)
scene.collection.objects.link(jaw)
jaw.parent = head
jaw.location = head.matrix_world.inverted() @ Vector((0,-1.48,3.02))
jaw.empty_display_size = .18
jaw['Open'] = 0.0
jaw.id_properties_ui('Open').update(min=0,max=1)
def drive(curve, expression):
    d = curve.driver
    v = d.variables.new()
    v.name = 'gap'
    v.targets[0].id = jaw
    v.targets[0].data_path = '["Open"]'
    d.expression = expression

bpy.context.view_layer.update()
# Sculpt chin into the lower rim so there is no second floating chin.
bpy.data.objects.remove(objects['Mandible'],do_unlink=True)
rim=objects['Muzzle rim']
for i,v in enumerate(rim.data.vertices):
    if i<72:
        depth=max(0,2.91-(rim.matrix_world@v.co).z)
        v.co.z-=.16*depth
        v.co.y-=.08*depth
for obj in list(head.children):
    if obj.name in ('Fang.001','Fang.003') or obj.name.startswith('Tongue'):
        world = obj.matrix_world.copy()
        obj.parent = jaw
        obj.matrix_parent_inverse.identity()
        obj.matrix_world = world
        if obj.name.startswith('Tongue'):
            drive(obj.driver_add('location',1), f'{obj.location.y}+.105*(1-gap)')
            drive(obj.driver_add('location',2), f'{obj.location.z}+.19*(1-gap)')
drive(jaw.driver_add('location',1), f'{jaw.location.y}+.19*(1-gap)')
drive(jaw.driver_add('rotation_euler',0),'-.64*(1-gap)')
for name in ('Muzzle rim','Inner cheeks','Jaw ruff','Jaw ruff.001','Throat'):
    obj = objects[name]
    obj.shape_key_add(name='Roar')
    seal = obj.shape_key_add(name='Lip seal')
    for i,point in enumerate(seal.data):
        x,y,z = obj.matrix_world @ point.co
        if name.startswith('Jaw ruff') or name=='Throat':
            weight=max(0,min(1,(3.4-z)/.98))
            z+=weight*(.46 if name=='Throat' else .27)
            y-=weight*.18
            if name!='Throat': x*=1-.25*weight
            point.co = obj.matrix_world.inverted() @ Vector((x,y,z))
            continue
        depth = max(0,min(1,(z-2.48)/.86))
        outer = name=='Muzzle rim' and i<72
        if outer:
            z = 3.215 + (z-2.91)*.59
        else:
            z = 3.17 + (z-2.91)*.041
        z -= .13*x*x
        y -= .025*(1-depth)
        if name=='Inner cheeks': y-=.075
        point.co = obj.matrix_world.inverted() @ Vector((x,y,z))
    drive(seal.driver_add('value'),'1-gap')

for frame,value in [(1,0),(10,0),(17,.86),(20,1),(26,.92),(38,1),(45,1),(56,0)]:
    jaw['Open'] = float(value)
    jaw.keyframe_insert(data_path='["Open"]',frame=frame)
for frame,name in [(1,'Rest'),(10,'Chase begins'),(20,'Roar'),(45,'Recover')]:
    scene.timeline_markers.new(name,frame=frame)

# Keep armor profiles crisp while smoothing the underlying anatomy.
for obj in root.children_recursive:
    if obj.type!='MESH': continue
    if obj.name.startswith('Leaf blade'):
        for v in obj.data.vertices:
            if v.index%4==1: v.co.z+=.08
            v.co.z+=.13*max(0,v.co.y)
        obj.modifiers.clear()
    for m in list(obj.modifiers):
        if m.type=='WEIGHTED_NORMAL': obj.modifiers.remove(m)
        elif m.type=='BEVEL':
            m.segments=3
            m.harden_normals=False
    for p in obj.data.polygons: p.use_smooth=True
    sub=obj.modifiers.new('Sculpt finish','SUBSURF')
    sub.levels=1
    sub.render_levels=2
    if obj.name.startswith(('Brow','Chest chevron','Bracer','Pauldron','Citrus','Forged','Armor')):
        sub.subdivision_type='SIMPLE'
        obj.modifiers.new('Plate normals','WEIGHTED_NORMAL')

for mat in bpy.data.materials:
    if mat.name in ('EDF3FF','FFFFFF','FFF4D5','8B148E','170C23','BE243C','E53F53'): continue
    tree=mat.node_tree
    new=tree.nodes.new
    link=tree.links.new
    shader=tree.nodes.get('Principled BSDF')
    if not shader: continue
    color=shader.inputs['Base Color']
    rgb=color.default_value[:3]
    metal=mat.name in ('91C500','94C800','D7FF32','923AA9','B453C6','EBA4F5','80B500')
    fur=rgb[2]>rgb[1] and not metal
    shader.inputs['Roughness'].default_value=.42 if metal else .73
    shader.inputs['Metallic'].default_value=.27 if metal else 0
    if fur: shader.inputs['Sheen Weight'].default_value=.14
    coords=new('ShaderNodeTexCoord')
    coords.location=(-1050,250)
    scale=new('ShaderNodeVectorMath')
    scale.operation='MULTIPLY'
    scale.location=(-840,250)
    scale.inputs[1].default_value=(4,4,.65) if fur else (1,1,1)
    link(coords.outputs['Object'],scale.inputs[0])
    noise=new('ShaderNodeTexNoise')
    noise.location=(-620,250)
    noise.inputs['Scale'].default_value=15 if fur else 32
    noise.inputs['Detail'].default_value=3
    link(scale.outputs[0],noise.inputs[0])
    ramp=new('ShaderNodeValToRGB')
    ramp.location=(-350,350)
    for e,pos,factor in zip(ramp.color_ramp.elements,[.28,.72],[.57,1.32] if fur else [.76,1.18]):
        e.position=pos
        e.color=(*[v*factor for v in rgb],1)
    link(noise.outputs[0],ramp.inputs[0])
    link(ramp.outputs[0],color)
    bump=new('ShaderNodeBump')
    bump.location=(-310,0)
    bump.inputs['Strength'].default_value=.26 if fur else .14
    bump.inputs['Distance'].default_value=.018 if fur else .008
    link(noise.outputs[0],bump.inputs['Height'])
    link(bump.outputs[0],shader.inputs['Normal'])

# Scale the entire studio together to preserve lighting and framing.
for obj in list(scene.objects):
    if obj.parent: continue
    obj.location*=3
    obj.scale*=3
    if obj.type=='LIGHT': obj.data.energy*=9
scene.camera.data.ortho_scale*=3
scene.frame_set(1)
for o in scene.objects: o.select_set(False)
jaw.select_set(True)
bpy.context.view_layer.objects.active=jaw
scene.render.filepath='//GorillaPreview.png'
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'GiantGorillaHero.blend'),compress=True)
for f,name in [(20,'Chase'),(1,'Rest')]:
    scene.frame_set(f)
    scene.render.filepath=str(folder/('Gorilla'+name+'.png'))
    bpy.ops.render.render(write_still=True)
