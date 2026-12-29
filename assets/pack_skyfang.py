"""Bake Skyfang with independent shoulder-mounted wings from the neutral pose."""
from pathlib import Path
import math
import bpy
from pack_atlas import export_atlas

assert bpy.app.background
assets=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets/'SkyfangStudio/Skyfang.blend'))
rig=bpy.data.objects['Skyfang']
rig.rotation_euler.z=-math.pi/2
bpy.context.scene.frame_set(1)
groups={}
pivots={}
for ob in rig.children:
    key=ob.vertex_groups[0].name
    if ob.name=='Oral lining':
        name='Throat'
    elif key.startswith(('Front','Back','Hock')):
        name=('' if key.startswith('Front') else 'Rear')+('Left' if key.endswith('.R') else 'Right')
        key=('FrontUpper' if key.startswith('Front') else 'BackUpper')+key[-2:]
    elif key.startswith(('Wing','Wrist','Fan')):
        name='WingLeft' if key.endswith('.R') else 'WingRight'
        key='Wing'+key[-2:]
    elif key.startswith('Tail'):
        name,key='Tail','Tail.0'
    elif key.startswith('Ear') or key=='Head':
        name,key='Head','Head'
    elif key=='Jaw':
        name='Jaw'
    else:
        name,key='Body','Chest'
    x,y,z=rig.matrix_world @ rig.data.bones[key].head_local
    pivots[name]=(-x,z,y)
    groups.setdefault(name,[]).append(ob)
    for mod in ob.modifiers:
        if mod.type=='BEVEL':mod.segments=1
    if ob.name.startswith('Ice claw'):
        # The tips extend 0.0294 m through the original floor.
        for v in ob.data.vertices: v.co.z += .0294
    if name.startswith('Wing') or name == 'Tail':
        ob.modifiers.new('Game mesh','DECIMATE').ratio=.76
assert len(groups)==11
# Pin the top of the mouth lining to the palate as the lower edge stretches.
pivots['Throat']=(0,3.854*.53,-2.94*.53)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
height=max((o.matrix_world@v.co).z for o in rig.children for v in o.evaluated_get(dg).data.vertices)
assert 3.74<height<3.80
for leg in ('Left','Right','RearLeft','RearRight'):
    assert abs(min(v.co.z for o in groups[leg] for v in o.evaluated_get(dg).data.vertices)) < .0001
export_atlas(assets.parent/'shared/Geometry/38.txt','Skyfang',groups,pivots,1.35,{})
