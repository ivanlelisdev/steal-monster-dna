import bpy, hashlib
from pathlib import Path

root=Path(__file__).resolve().parent
for i in range(1,13):
    path=root/f'L{i:02}.blend'
    bpy.ops.wm.open_mainfile(filepath=str(path))
    s=bpy.context.scene
    assert s.camera and s.cycles.samples==48
    assert len(s.objects)>s['original_objects']
    assert hashlib.sha256((root.parent/'v02'/s['baseline']).read_bytes()).hexdigest()==s['sha256']
    assert path.with_suffix('.png').stat().st_size>0
print('Verified all 12 scenes')
