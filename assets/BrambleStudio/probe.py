import bpy as b
from mathutils import Vector as V
b.ops.wm.open_mainfile(filepath='Lookback.blend')
s=b.context.scene;s.frame_set(85);r=s.objects['Bramblehorn'];p=r.pose.bones['Head'];M=s.camera.matrix_world.inverted()@p.matrix@p.bone.matrix_local.inverted()
for a in [(0,0,0),(1,0,0),(0,1,0),(0,0,1),(2.03,0,2.7),(1.4,-.48,2.94),(.75,-2.68,3.8)]:print(a,tuple(M@(V(a)*.274)/.274))
