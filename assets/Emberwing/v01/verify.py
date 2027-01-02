"""Round-trip check for the editable scene and delivery."""
from pathlib import Path
import bpy as b
import numpy as np
from PIL import Image,ImageDraw,ImageFont
assert b.app.background
root=Path(__file__).resolve().parent
def inspect(source):
    scene=b.context.scene
    rig=next(o for o in scene.objects if o.type=='ARMATURE')
    m=next(o for o in scene.objects if o.type=='MESH' and o.parent==rig)
    assert len(m.data.uv_layers) and len(m.data.materials)==1
    assert all(len(v.groups)==1 and v.groups[0].weight>.999 for v in m.data.vertices)
    print(m.name,len(m.data.loop_triangles),len(rig.pose.bones),list(m.dimensions))
    samples=[]
    assert len(rig.pose.bones)==29
    assert sum(node.type=='TEX_IMAGE' for node in m.data.materials[0].node_tree.nodes)>=3
    for f in range(1,122):
        scene.frame_set(f)
        samples.append([tuple(rig.matrix_world @ p.head) for p in sorted(rig.pose.bones,key=lambda x:x.name)]+
                       [tuple((rig.matrix_world @ p.matrix @ p.bone.matrix_local.inverted()).to_3x3() @ axis)
                        for p in sorted(rig.pose.bones,key=lambda x:x.name) for axis in axes])
        if source:
            assert abs(abs(rig.pose.bones['Mandible.L'].rotation_euler.y)-.52*rig['JawOpen'])<.001
            if 49<=f<=70:
                obj=m.evaluated_get(b.context.evaluated_depsgraph_get())
                low=[min(v.co.z for v in obj.data.vertices if v.groups[0].group==g.index) for g in m.vertex_groups if g.name.startswith('Tibia')]
                assert min(low)>-.0001 and sum(v<.0001 for v in low)>=3
    return np.array(samples),len(m.data.loop_triangles),np.array(m.dimensions)
from mathutils import Vector
axes=[Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))]
b.ops.wm.open_mainfile(filepath=str(root/'Emberwing.blend'))
a,n,d=inspect(True)
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(root/'Emberwing.glb'))
c,k,e=inspect(False)
print('Pivot delta',np.abs(a-c).max())
assert n==k and np.allclose(d,e,atol=.0001) and np.max(abs(a-c))<.0002
def sheet(names,title,file):
    page=Image.new('RGB',(1536,1024),'white')
    draw=ImageDraw.Draw(page)
    font=lambda size:ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',size)
    draw.text((768,40),title,'#070e44',font(78),anchor='mm')
    for j,(name,label) in enumerate(names):
        tile=Image.open(root/(name+'.png')).convert('RGBA')
        tile.thumbnail((484,360))
        x=256+512*(j%3)
        y=279+445*(j//3)
        page.paste(tile,(x-tile.width//2,y-tile.height//2),tile)
        draw.text((x,y+202),label,'#070e44',font(37),anchor='mm')
    page.save(root/(file+'.jpg'),quality=95)
sheet([('Hero','FRONT ¾'),('Front','FRONT'),('Side','SIDE'),('RearQuarter','REAR ¾'),('Rear','BACK'),('Top','TOP')],'EMBERWING','Sheet')
sheet([('Face','REST'),('Strike','STRIKE'),('Stride','STRIDE'),('Flight','FLIGHT'),('Scale','1.8 M'),('Hero','NEUTRAL')],'EMBERWING','Motion')
for name in ['Sheet','Motion','Hero']:
    tile=Image.open(root/(name+('.png' if name=='Hero' else '.jpg')))
    tile.thumbnail((120,96) if name=='Hero' else (825,550))
    tile.save(root/(name+'Check.png'))
