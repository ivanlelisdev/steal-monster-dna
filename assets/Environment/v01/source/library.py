"""Package the runtime batches once each. Placement stays in the Zone modules."""
import base64
import json
import struct
from pathlib import Path

import bpy
import numpy as np

base = Path(__file__).resolve().parents[1]
out = base / "exports/BiomeLibrary.glb"
zones = base.parents[2] / "shared/Landscape"
bpy.ops.wm.read_factory_settings(use_empty=True)
colors = {}
expected = {}
material = bpy.data.materials.new("BiomeAtlas")
material.use_nodes = True
for zone in sorted(zones.glob("Zone*.luau")):
    rows = json.loads(zone.read_text()[7:].replace("{", "[").replace("}", "]"))
    for i, (data, offset, poses) in enumerate(rows):
        label, _, palette, vertices, faces = data
        name = f"{zone.stem}_{i:02}_{label}"
        points = [(x*.28/128, -z*.28/128, y*.28/128)
                  for x,y,z in struct.iter_unpack("<hhh", base64.b64decode(vertices))]
        triangles = list(struct.iter_unpack("<HHHB", base64.b64decode(faces)))
        # Remove coincident faces after quantization. Roblox renders both sides.
        triangles = list({tuple(sorted(t[:3])): t for t in triangles if len(set(t[:3])) == 3}.values())
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(points, [], [t[:3] for t in triangles])
        assert not mesh.validate() and 0 < len(triangles) < 20000
        uv = mesh.uv_layers.new()
        for j, (*_, index) in enumerate(triangles):
            color = palette[index]
            k = colors.setdefault(color, len(colors))
            for n, (u,v) in enumerate(((.3,.3),(.7,.3),(.5,.7))):
                uv.data[3*j+n].uv = ((k%32+u)/32, (k//32+v)/32)
        mesh.materials.append(material)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        expected[name] = len(triangles), np.ptp(points, axis=0)
assert len(colors) <= 1024 and len(expected) == 105
pixels = np.ones((32,32,4), dtype=np.float32)
for color,k in colors.items():
    pixels[k//32,k%32,:3] = np.array(list(bytes.fromhex(color)))/255
image = bpy.data.images.new("BiomePalette", 512,512,alpha=False)
image.pixels.foreach_set(pixels.repeat(16,0).repeat(16,1).ravel())
image.pack()
tree = material.node_tree
texture = tree.nodes.new("ShaderNodeTexImage")
texture.image = image
tree.links.new(texture.outputs[0],tree.nodes["Principled BSDF"].inputs["Base Color"])
bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", export_yup=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(out))
assert set(expected) == set(bpy.data.objects.keys())
for o in bpy.data.objects:
    count, size = expected[o.name]
    assert len(o.data.polygons) == count and np.allclose(o.dimensions,size,atol=.0001)
    assert o.data.uv_layers and o.active_material
atlas = bpy.data.images["BiomePalette"]
rgb = np.array(atlas.pixels[:]).reshape(512,512,4)[8::16,8::16,:3]
assert np.allclose(rgb, pixels[:,:,:3], atol=.005)
print("Verified",len(expected),sum(x[0] for x in expected.values()),len(colors))
