import bpy as b
from pathlib import Path
D=Path(__file__).resolve().parents[1]
b.ops.wm.open_mainfile(filepath=str(D/'source/MossKong_Master.blend'))
s=b.context.scene
assert len([o for o in s.objects if o.type=='CAMERA'])==6
assert all(i.packed_file for i in b.data.images if i.source=='FILE' and i.type=='IMAGE')
assert all(o.data.uv_layers for o in s.objects if o.type=='MESH' and not o.hide_render)
print('Packed',sum(bool(i.packed_file) for i in b.data.images),flush=True)
s.cycles.device='CPU';s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.samples=4;s.render.resolution_percentage=23;s.render.filepath=str(D/'qa/Reopen.png')
b.ops.render.render(write_still=True)
