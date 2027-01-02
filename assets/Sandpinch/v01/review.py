"""Run in background bpy after build.py."""
import bpy as b
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os

assert b.app.background
os.chdir(Path(__file__).resolve().parent)
b.ops.wm.open_mainfile(filepath=str(Path('Sandpinch.blend').resolve()))
s=b.context.scene
rig=b.data.objects['Sandpinch']
shell=b.data.objects['Sandpinch.Shell']
assert all(len(v.groups)==1 and v.groups[0].weight==1 for v in shell.data.vertices)
assert all(0<=c<=1 for pt in shell.data.uv_layers.active.data for c in pt.uv)
assert all(len(g.vertices)>2 for g in shell.data.polygons)
before={bone.name:bone.parent.name if bone.parent else None for bone in rig.data.bones}
def snapshot(frame):
    s.frame_set(frame)
    return [tuple(rig.pose.bones[n].head) for n in before]
poses={f:snapshot(f) for f in (1,14,27,37,65,69)}
assert poses[1]==poses[27]==poses[69] and poses[14]!=poses[1]
s.frame_set(1)
# Temporary human silhouette with feet at zero, crown at 1.8 m.
half=[(0,1.8),(.075,1.78),(.098,1.69),(.08,1.59),(.055,1.56),(.212,1.5),(.26,1.43),(.34,.86),(.278,.82),(.184,1.26),(.146,1.13),(.19,.92),(.162,.13),(.202,0),(.06,0),(.026,.79),(0,.82)]
profile=half+[(-x,z) for x,z in half[-2:0:-1]]
mesh=b.data.meshes.new('Temporary human')
mesh.from_pydata([(x-.61,0,z) for x,z in profile],[],[list(reversed(range(len(profile))))])
human=b.data.objects.new('1.80 m',mesh)
s.collection.objects.link(human)
b.context.view_layer.update()
assert abs(human.dimensions.z-1.8)<.001 and .6<shell.dimensions.z<.85
camera=s.camera
camera.location=(0,-5,.91)
camera.rotation_euler=(1.5707963,0,0)
camera.data.ortho_scale=2
mat=b.data.materials.new('Scale silhouette')
mat.diffuse_color=(.045,.063,.1,1)
mesh.materials.append(mat)
rig.location.x=.45
s.cycles.samples=5
s.render.resolution_x=s.render.resolution_y=450
s.render.filepath=str(Path('qa/Scale.png').resolve())
b.ops.render.render(write_still=True)
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=str(Path('export/Sandpinch.glb').resolve()))
s=b.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
assert before=={bone.name:bone.parent.name if bone.parent else None for bone in rig.data.bones}
assert len(b.data.actions)>0
assert len([i for i in b.data.images if i.packed_file])>=2
print('Reimport actions',list(b.data.actions.keys()),flush=True)
def frame(n):
    a=Image.open('qa/'+n+'.png').convert('RGBA')
    out=Image.new('RGB',a.size,'white')
    out.paste(a,mask=a.getchannel('A'))
    return out
def board(items,cols,cell,name):
    result=Image.new('RGB',(cell*cols,(cell+32)*((len(items)+cols-1)//cols)),'white')
    font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',18)
    for i,(a,label) in enumerate(items):
        x,y=i%cols*cell,i//cols*(cell+32)
        a.thumbnail((cell,cell))
        result.paste(a,(x+(cell-a.width)//2,y+(cell-a.height)//2))
        ImageDraw.Draw(result).text((x+cell//2,y+cell+10),label,font=font,fill='#192344',anchor='mm')
    result.save('qa/'+name+'.jpg',quality=96)
ref=Image.open('../../concepts/Sandpinch-Turnaround.png')
names=['Hero','Front','Side','RearAngle','Rear','Top']
board([(frame(n),n) for n in names],3,440,'Turnaround')
board([(ref.crop((i*512,78,i*512+512,458)),'Reference') for i in range(3)]+[(frame(n),n) for n in names[:3]],3,320,'Comparison')
board([(frame(n),n) for n in ['Face','Guard','Gameplay','Scale']],2,310,'Review')
