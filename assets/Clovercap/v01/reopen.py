import bpy as b
from pathlib import Path
p=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(p/'Clovercap_Master.blend'))
s=b.context.scene
assert len([i for i in b.data.images if i.packed_file])>=6
dg=b.context.evaluated_depsgraph_get()
for o in s.objects:
 if o.type=='MESH' and ('pad' in o.name or 'heel' in o.name):
  assert abs(min((o.matrix_world@v.co).z for v in o.evaluated_get(dg).data.vertices))<.001
print('Verified',len(s.objects),'objects',len(b.data.cameras),'cameras')
s.cycles.samples=5;s.render.resolution_percentage=20;s.render.filepath=str(p/'qa/Reopened.png')
b.ops.render.render(write_still=True)
