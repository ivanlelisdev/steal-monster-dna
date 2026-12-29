from pathlib import Path
import bpy as b
from mathutils import Vector as V
import sys
out=Path.cwd()
b.ops.wm.open_mainfile(filepath=str(out/'Frostbite.blend'))
sc=b.context.scene;cam=sc.camera;floor=sc.objects['Studio floor'];human=b.data.collections['Scale guide - 1.80 m']
S=.293
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
src=Path('frost.py').read_text()
exec(src[src.index('def view('):src.index('for ob in meshes:')])
exec(src[src.index('for name,f,v,w,t in'):])
