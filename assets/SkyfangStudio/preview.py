import bpy as b
from pathlib import Path
out=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(out/'Skyfang.blend'))
s=b.context.scene
for o in s.objects['Skyfang'].children:o.hide_render=True
b.ops.import_scene.gltf(filepath=str(out/'Delivery/Skyfang.glb'))
s.frame_set(25);s.camera.data.ortho_scale=13.14*.53;s.render.resolution_x=720;s.render.resolution_y=540
s.render.filepath=str(out/'Portable.png');b.ops.render.render(write_still=True)

