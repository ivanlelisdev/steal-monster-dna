"""Bake the closed Toxin Shark swim rig, including its independent venom drip."""
import math
from pathlib import Path

import bpy
import bmesh
from pack_atlas import export_atlas

assert bpy.app.background
assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "ToxinStudio/ToxinShark.blend"))
rig = bpy.data.objects["ToxinShark"]
assert rig["species"] == 26
rig.data.pose_position = "REST"
rig.rotation_euler.z = -math.pi / 2
bpy.context.view_layer.update()

# The original mantle is skinned. Overlap the two rigid sections at the
# caudal joint, tapering the hidden end so it won't flicker through the body.
body = bpy.data.objects["Mantle"]
tail = body.copy()
tail.data = body.data.copy()
bpy.context.scene.collection.objects.link(tail)
for ob in (body, tail):
    mesh = bmesh.new()
    mesh.from_mesh(ob.data)
    assert len(mesh.verts) == 15 * 24
    cut = [v for v in mesh.verts if (v.index < 4 * 24 if ob == body else v.index >= 6 * 24)]
    bmesh.ops.delete(mesh, geom=cut, context="VERTS")
    rim = [e for e in mesh.edges if e.is_boundary]
    assert len(rim) == 24
    if ob == tail:
        for v in mesh.verts:
            if v.is_boundary:
                v.co.y *= .72
                v.co.z = .153 * 2.35 + (v.co.z - .153 * 2.35) * .72
    bmesh.ops.holes_fill(mesh, edges=rim)
    mesh.to_mesh(ob.data)
    mesh.free()

bones = {"Body":"Spine", "Head":"Head", "Jaw":"Jaw", "Venom":"Venom",
         "FinLeft":"Pectoral.L", "FinRight":"Pectoral.R", "Tail":"Caudal", "Fork":"Fork"}
groups, pivots = {}, {}
for name, bone in bones.items():
    x, y, z = rig.matrix_world @ rig.data.bones[bone].head_local
    pivots[name] = (-x, z, y)
    groups[name] = []
by_bone = {v:k for k,v in bones.items()}
for ob in rig.children:
    key = ob.vertex_groups[0].name
    if ob == tail or ob.name == "Anal fin":
        name = "Tail"
    elif ob == body or key == "Peduncle":
        name = "Body"
    elif ob.name == "Pharynx":
        name = "Head"
    else:
        name = by_bone[key]
    groups[name].append(ob)
    for mod in ob.modifiers:
        if mod.type == "BEVEL":
            mod.segments = 1
assert all(groups.values()) and pivots["FinLeft"][0] < 0 < pivots["FinRight"][0]
bpy.context.view_layer.update()
export_atlas(assets.parent / "shared/Geometry/26.txt", "Toxin", groups, pivots, .75 / .153, {})
