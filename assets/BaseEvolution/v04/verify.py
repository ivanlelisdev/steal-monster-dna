"""Verify saved scenes and optionally render isolated FX passes to a temporary folder."""
import bpy as b, hashlib,sys,tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
frames=Path(tempfile.gettempdir())/'BaseV04Motion'
for n in map(int,sys.argv[sys.argv.index('--')+1:]):
    src=root/f'L{n:02}.blend'
    b.ops.wm.open_mainfile(filepath=str(src))
    s=b.context.scene
    assert hashlib.sha256((root.parent/'v03'/src.name).read_bytes()).hexdigest()==s['sha256']
    group=b.data.collections['04 • Animated effects']
    assert len(s.objects)==s['original_objects']+len(group.objects)
    assert s.render.fps==24 and s.frame_end==48
    def pose(f):
        s.frame_set(f)
        return [tuple(o.location[:]+o.scale[:]+o.rotation_euler[:]) for o in group.objects]
    assert pose(1)==pose(49) and pose(1)!=pose(13)
    print('PASS',n,len(group.objects),flush=True)
    if '--motion' not in sys.argv:continue
    for o in s.objects:
        o.hide_render=o!=s.camera and o.name not in group.objects
    s.camera.data.dof.use_dof=False
    s.world.node_tree.nodes['Background'].inputs[1].default_value=0
    s.render.film_transparent=False
    s.render.use_persistent_data=True
    s.render.resolution_x=1600;s.render.resolution_y=330
    s.render.filepath=str(frames/f'{n:02}_')
    s.cycles.device='CPU';s.cycles.samples=3;s.cycles.use_denoising=False
    s.view_settings.view_transform='Standard'
    s.view_settings.exposure=-1.35
    b.ops.render.render(animation=True)
