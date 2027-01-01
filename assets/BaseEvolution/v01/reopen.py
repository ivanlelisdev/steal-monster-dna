from pathlib import Path
import bpy as b
p=Path(__file__).resolve().parent.parent/'v02'
files=sorted(p.glob('*.blend'))
assert len(files)==12
for f in files:
 b.ops.wm.open_mainfile(filepath=str(f))
 s=b.context.scene
 assert s.camera and s.render.resolution_x==2500 and len(s.objects)>80
 print('Verified',f.name,len(s.objects),flush=True)
