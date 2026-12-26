"""Export the closed-jaw Magma Dragon as rigid, separately posed Sculpt meshes."""
import base64
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import bpy
import numpy as np
import xatlas
import zstandard
from pack_sculpt import bake, encode

if not bpy.app.background:
    raise RuntimeError("Run in a separate background process")

assets = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(assets / "MagmaDragon.blend"))
bpy.context.scene.frame_set(1)
root = bpy.data.objects["Magma Dragon"]
groups, pivots = {}, {}
graph = bpy.context.evaluated_depsgraph_get()
for joint in root.children_recursive:
    if joint.type != "EMPTY":
        continue
    name = joint.name.removeprefix("Arm")
    x, y, z = joint.matrix_world.translation
    pivots[name] = (-x, z, y)
    groups[name] = [obj for obj in joint.children if obj.type == "MESH"]
    for obj in groups[name]:
        mesh = obj.evaluated_get(graph).data
        # Preserve small details, including the eye glints and individual teeth.
        count = len(mesh.loop_triangles)
        target = max(40, min(420, count * .038))
        if obj.name.startswith(("Sunfire sail", "Axillary web")):
            target = 430
        elif obj.name.startswith("Lava seam"):
            target = 48
        obj.modifiers.new("Game mesh", "DECIMATE").ratio = min(1, target / count)
assert set(groups) == {"Body", "Left", "Right", "RearLeft", "RearRight", "Tail",
                       "Head", "Jaw", "WingLeft", "WingRight"}
assert len(groups["Jaw"]) == 11 and bpy.data.objects["Jaw"].parent.name == "Head"
bpy.context.view_layer.update()

# Bake all pieces in one pass, preserving local texture coordinates on each module.
scene = bpy.context.scene
pts, faces, flame, coords, mats, ids = [], [], [], [], [], []
for objects in groups.values():
    for obj in sorted(objects, key=lambda o: o.name):
        mesh = obj.evaluated_get(graph).data
        mat = mesh.materials[0]
        if mat not in mats:
            mats.append(mat)
        ids.extend([mats.index(mat)] * len(mesh.loop_triangles))
        offset = len(pts)
        faces.extend([offset + i for i in f.vertices] for f in mesh.loop_triangles)
        pts.extend(obj.matrix_world @ v.co for v in mesh.vertices)
        coords.extend(v.co.copy() for v in mesh.vertices)
        layer = mesh.color_attributes.get("Flame")
        if layer:
            flame.extend(v.color[:] for v in layer.data)
        else:
            flame.extend([(0, 0, 0, 1)] * len(mesh.vertices))

mesh = bpy.data.meshes.new("Color bake")
mesh.from_pydata(pts, [], faces)
mesh.update()
for mat in mats:
    mesh.materials.append(mat)
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    coord = next((node for node in tree.nodes if node.type == "TEX_COORD"), None)
    if coord:
        attr = tree.nodes.new("ShaderNodeAttribute")
        attr.attribute_name = "Rest"
        for link in list(coord.outputs["Object"].links):
            tree.links.new(attr.outputs["Vector"], link.to_socket)
    emit = tree.nodes.new("ShaderNodeEmission")
    color = shader.inputs["Base Color"]
    emit.inputs["Color"].default_value = color.default_value
    if color.links:
        source = color.links[0].from_socket
        strength = shader.inputs["Emission Strength"]
        if strength.links:
            # Attenuate point-sampled magma seams so interpolation doesn't flood whole scales.
            mix = tree.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = "ADD"
            tree.links.new(strength.links[0].from_socket, mix.inputs[0])
            tree.links.new(source, mix.inputs[1])
            mix.inputs[2].default_value = tuple(c * .13 for c in shader.inputs["Emission Color"].default_value)
            source = mix.outputs[0]
        tree.links.new(source, emit.inputs["Color"])
    tree.links.new(emit.outputs[0], tree.nodes["Material Output"].inputs["Surface"])
for i, poly in zip(ids, mesh.polygons):
    poly.material_index = i
layer = mesh.attributes.new("Rest", "FLOAT_VECTOR", "POINT")
for p, v in zip(coords, layer.data):
    v.vector = p
layer = mesh.color_attributes.new("Flame", "FLOAT_COLOR", "POINT")
for p, v in zip(flame, layer.data):
    v.color = p
layer = mesh.color_attributes.new("RGB", "FLOAT_COLOR", "POINT")
mesh.color_attributes.active_color = layer
target = bpy.data.objects.new("Bake", mesh)
scene.collection.objects.link(target)
bpy.ops.object.select_all(action="DESELECT")
target.select_set(True)
bpy.context.view_layer.objects.active = target
scene.cycles.samples = 1
scene.cycles.use_denoising = False
bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")

colors = bytes(round(255 * min(1, max(0, c)) ** (1 / 2.2))
               for v in layer.data for c in v.color[:3])
assert len(colors) == 3 * len(pts) and max(colors) == 255
path = assets.parent / "shared/Geometry/34.txt"
# Preserve the original guardian height and clear the tail tip from the floor.
with TemporaryDirectory() as directory:
    geometry = Path(directory) / "dragon.txt"
    bake(geometry, groups, pivots, 3.835 / 36.27, {"Tail": .019})
    parts = json.loads(geometry.read_text())
offset = 0
for part in parts:
    count = len(base64.b64decode(part[3])) // 2
    part[2] = ["F35303" if h == "Molten silk" else h for h in part[2]]
    part.append(encode(colors[offset:offset + count]))
    offset += count
assert offset == len(colors)
payload = json.dumps(parts, separators=(",", ":"))
assert len(payload) < 900_000

# Build the atlas over the same ordered triangles that pack_sculpt writes.
atlas = xatlas.Atlas()
atlas.add_mesh(np.asarray(pts, dtype=np.float32), np.asarray(faces, dtype=np.uint32))
options = xatlas.PackOptions()
options.resolution = 1024
options.padding = 4
atlas.generate(pack_options=options)
mapping, indices, uv = atlas[0]
assert atlas.atlas_count == 1 and np.array_equal(mapping[indices], faces)
uv = uv[indices.ravel()]
assert uv.min() >= 0 and uv.max() <= 1

mesh.uv_layers.new(name="Atlas").data.foreach_set("uv", uv.ravel())
atlas_image = bpy.data.images.new("Scales", 1024, 1024, alpha=False, float_buffer=True)
for mat in mats:
    tree = mat.node_tree
    node = tree.nodes.new("ShaderNodeTexImage")
    node.image = atlas_image
    tree.nodes.active = node
    for n in tree.nodes:
        if n.type == "MIX_RGB" and n.blend_type == "ADD":
            n.inputs[2].default_value = (3, .26, .009, 1)
        if n.type == "MATH" and n.operation == "LESS_THAN":
            n.inputs[1].default_value = .054
bpy.ops.object.bake(type="EMIT", target="IMAGE_TEXTURES", margin=4, margin_type="EXTEND")
pixels = np.empty(1024 * 1024 * 4, dtype=np.float32)
atlas_image.pixels.foreach_get(pixels)
rgba = np.rint(255 * np.clip(pixels.reshape(1024, 1024, 4)[::-1], 0, 1) ** (1 / 2.2)).astype(np.uint8)
# Seven-bit channels keep the compressed image within two StringValues.
rgba = ((rgba.astype(np.uint16) * 127 + 127) // 255 * 255 // 127).astype(np.uint8)
rgba[:, :, 3] = 255
compressed = encode(zstandard.ZstdCompressor(level=17).compress(rgba.tobytes()))
assert 800_000 < len(compressed) <= 1_600_000
uv[:, 1] = 1 - uv[:, 1]
packed = np.rint(uv * 65535).astype("<u2")
offset = 0
corners = []
for part in parts:
    count = len(base64.b64decode(part[4])) // 7 * 3
    corners.append(encode(packed[offset:offset + count].tobytes()))
    offset += count
assert offset == len(uv)

path.write_text(payload, encoding="ascii")
path.with_name("DragonUV.txt").write_text(json.dumps(corners, separators=(",", ":")), encoding="ascii")
path.with_name("Dragon1.txt").write_text(compressed[:800_000], encoding="ascii")
path.with_name("Dragon2.txt").write_text(compressed[800_000:], encoding="ascii")
