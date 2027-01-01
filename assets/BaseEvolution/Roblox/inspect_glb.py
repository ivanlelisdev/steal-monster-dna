"""Inspect the actual GLB modules from the V04 camera in Blender."""
import bpy as b,sys
from pathlib import Path
root=Path(__file__).resolve().parent
for n in map(int,sys.argv[sys.argv.index('--')+1:]):
    b.ops.wm.open_mainfile(filepath=str(root.parent/'v04'/f'L{n:02}.blend'))
    s=b.context.scene
    for o in list(s.objects):
        if o.type not in ('LIGHT','CAMERA'):o.hide_render=True
    b.ops.import_scene.gltf(filepath=str(root/'exports'/f'L{n:02}.glb'))
    for o in list(s.objects):
        if o.type!='MESH' or o.hide_render:continue
        label,mode=o.name.split('_')[1:3]
        if mode=='Lens':o.hide_render=True
        for i,x in enumerate(dict(Entry=[0],Post=[-32,-24,-16],Span=[-28,-20,-11 if n==1 else -11.35],Chamber=[16.5,23.5],Dock=[20],Console=[20],Left=[20],Right=[20])[label]):
            ob=o if not i else o.copy()
            if i:s.collection.objects.link(ob)
            if label=='Span' and i==2:ob.scale.x*=1.25 if n==1 else 9.3/8
            ob.location=(x,0 if n==1 else -24,0)
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX';prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    s.cycles.samples=5
    s.render.resolution_x=1040;s.render.resolution_y=214
    s.render.filepath=str(root/f'Pilot{n}.png')
    b.ops.render.render(write_still=True)
