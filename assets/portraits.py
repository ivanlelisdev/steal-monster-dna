"""Bake instant UI portraits from the same packed vertices as the Roblox skins."""
import base64
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import zstandard as zstd

shared = Path(__file__).resolve().parents[1] / "shared"
decode = base64.b64decode
edge = 192

def unit(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def portrait(i):
    source = (shared / "Geometry" / f"{i}.txt").read_text()
    if source.startswith("Z:"):
        source = zstd.ZstdDecompressor().decompress(decode(source[2:]))
    eye = unit(np.array([.65,.23,-1]))
    right = unit(np.cross([0,1,0],-eye))
    camera = np.stack([right,np.cross(eye,right),eye],axis=1)
    faces, colors = [], []
    for part in json.loads(source):
        vertices = np.frombuffer(decode(part[3]),'<i2').reshape(-1,3) @ camera
        records = np.frombuffer(decode(part[4]),dtype=[('v','<u2',3),('color','u1')])
        faces.append(vertices[records['v']])
        if len(part)>6 and part[6]:
            rgb = np.frombuffer(decode(part[6]),'u1').reshape(-1,3)
            colors.append(rgb[records['v']].mean(axis=1))
        else:
            palette = np.array([list(bytes.fromhex(c)) for c in part[2]])
            colors.append(palette[records['color']])
    triangles = np.concatenate(faces)
    normals = unit(np.cross(triangles[:,1]-triangles[:,0], triangles[:,2]-triangles[:,0]))
    light = .72+.43*np.abs(normals @ unit(np.array([-.45,-.8,.6])))
    rgb = np.clip(np.concatenate(colors)*light[:,None],0,255).astype('uint8')
    xy = triangles[:,:,:2]
    lo,hi = xy.min(axis=(0,1)),xy.max(axis=(0,1))
    pixels = ((xy-(lo+hi)/2)*edge*1.92/max(hi-lo)+edge).astype(int).reshape(-1,6).tolist()
    image = Image.new("RGBA",(edge*2,edge*2))
    draw = ImageDraw.Draw(image)
    for idx in triangles[:,:,2].mean(axis=1).argsort():
        draw.polygon(pixels[idx],tuple(rgb[idx]))
    return image.resize((edge,edge),Image.Resampling.LANCZOS)

if __name__ == "__main__":
    folder = shared / "Portraits"
    folder.mkdir(exist_ok=True)
    for i in range(1,45):
        data = zstd.ZstdCompressor(level=12).compress(portrait(i).tobytes())
        (folder / f"{i}.txt").write_bytes(base64.b64encode(data))
