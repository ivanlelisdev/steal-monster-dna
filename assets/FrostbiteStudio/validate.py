from pathlib import Path
import bpy as b,json,struct
p=Path('Delivery/Frostbite.glb').read_bytes()
d=json.loads(p[20:20+struct.unpack_from('<I',p,12)[0]])
assert len(d['meshes'])==len(d['skins'])==1 and len(d['skins'][0]['joints'])==28
assert len(d['animations']) and len(d['images'])>=4
for part in d['meshes'][0]['primitives']:
 a=part['attributes']
 assert {'NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}<=set(a)
 uv=d['accessors'][a['TEXCOORD_0']]
 print('UV',uv)
print('animations',len(d['animations']),'textures',len(d['images']))
b.ops.wm.open_mainfile(filepath=str(Path('Frostbite.blend').resolve()))
s=b.context.scene
s.frame_set(25)
s.camera.data.ortho_scale=10.24*.293;s.camera.location.z+=.54*.293
b.ops.wm.save_as_mainfile(filepath=str(Path('Pounce.blend').resolve()))

