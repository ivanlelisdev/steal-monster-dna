import bpy as b,math
from pathlib import Path
out=Path(__file__).resolve().parent
b.ops.wm.open_mainfile(filepath=str(out/'Cryorex.blend'))
s=b.context.scene;r=s.objects['Cryorex'];dg=b.context.evaluated_depsgraph_get()
feet=[o for o in r.children if o.name.startswith(('Heel','Toe','Talon'))]
print(len(r.children),'modules',len(r.data.bones),'bones')
for o in r.children:
 assert o.data.uv_layers and o.parent==r and all(abs(sum(g.weight for g in v.groups)-1)<.0001 for v in o.data.vertices)
 assert all(g.name in r.data.bones for g in o.vertex_groups)
 assert all(abs(x-1)<.00001 for x in o.scale)
z=[]
for f in range(1,122):
 s.frame_set(f)
 z.append(min((o.matrix_world@v.co).z for o in feet for v in o.evaluated_get(dg).data.vertices))
 assert all(math.isfinite(n) for p in r.pose.bones for row in p.matrix for n in row)
 if f in [1,34,121]:print('Jaw',f,r['Jaw Open'],r.pose.bones['Jaw'].rotation_axis_angle[0])
print('Sole deviation',max(map(abs,z)))
assert max(map(abs,z))<.001
s.frame_set(1)
for o in r.children:print(o.name,','.join(g.name for g in o.vertex_groups))
from mathutils.bvhtree import BVHTree
sabers=[o for o in r.children if o.name.startswith('Saber')]
lower=[o for o in r.children if 'Jaw' in o.vertex_groups]
assert len(sabers)==2 and len(lower)>6
for f in range(1,122):
 s.frame_set(f)
 trees=[BVHTree.FromObject(o,dg) for o in lower]
 for o in sabers:
  t=BVHTree.FromObject(o,dg)
  assert not any(t.overlap(a) for a in trees),(f,o.name)
print('Saber clearance passed')
import bmesh
core=s.objects['Core']
bm=bmesh.new();bm.from_mesh(core.data)
assert all(e.is_manifold for e in bm.edges)
seen=set();stack=[next(iter(bm.verts))]
while stack:
 v=stack.pop()
 if v in seen:continue
 seen.add(v)
 stack.extend(e.other_vert(v) for e in v.link_edges)
assert len(seen)==len(bm.verts)
bm.free()
print('Watertight connected torso and arms')
for f in (1,12,25,34,42,51,71,81,91,121):
 s.frame_set(f)
 t=BVHTree.FromObject(core,dg)
 for o in r.children:
  if o.name.startswith(('Knuckle',)):
   assert t.overlap(BVHTree.FromObject(o,dg)),(f,o.name)
print('Hand contacts passed')
