import bpy as b
from pathlib import Path
p=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(p/'Clovercap_Master.blend'))
s=b.context.scene
prefs=b.context.preferences.addons['cycles'].preferences
prefs.compute_device_type='CUDA';prefs.refresh_devices()
if any(x.type=='CUDA' for x in prefs.devices):
 for x in prefs.devices:x.use=x.type=='CUDA'
 s.cycles.device='GPU'
for g in ['Upper','Lower']:
 root=b.data.objects[g+' clover • four leaflets']
 assert len([x for x in root.children if 'Leaf' in x.name])==4
assert b.data.objects['Stem'].type=='CURVE'
s.objects['Shadow'].hide_render=True
s.render.filepath=str(p/'Delivery/Clovercap_Transparent.png')
b.ops.render.render(write_still=True)
