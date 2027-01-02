"""Rebuild static Roblox imports from the same packed Blender geometry used by Studio.
Run with Python 3.14, Pillow and numpy from the repository root.
"""
import base64, json, re, struct
from compression import zstd
from pathlib import Path
import numpy as np
from PIL import Image

root = Path("shared/Geometry")
out = Path("assets/StaticExports")
out.mkdir(exist_ok=True)
decode = base64.b64decode
def inflate(text):
    return zstd.decompress(decode(text))

def image(path, size, pixels):
    assert len(pixels) == size[0]*size[1]*4
    img = Image.frombytes("RGBA", size, pixels)
    img.save(out / (path+".png"))
    return img

def sheets():
    image("HudAtlas", (960,384), inflate(Path("client/HudAtlas.txt").read_text()))
    for folder, name, size in [("client/TrailArt","Trail",(224,196)),("shared/Portraits","Portrait",(192,192))]:
        sheet = Image.new("RGBA",(size[0]*5,size[1]*5))
        for f in Path(folder).glob("*.txt"):
            raw = decode(f.read_text())
            if f.stem == "Header":
                image("TrailHeader",(640,58),raw)
                continue
            i = int(f.stem)-1
            if name == "Portrait":
                raw = zstd.decompress(raw)
            w,h = size
            i %= 25
            page = (int(f.stem)-1)//25
            key = name+str(page)
            if key not in pages:
                pages[key] = Image.new("RGBA",sheet.size)
            pages[key].paste(Image.frombytes("RGBA",size,raw),(i%5*w,i//5*h))
    for name, img in pages.items():
        img.save(out/(name+".png"))

pages = {}
sheets()

class Library:
    def __init__(self):
        self.blob = bytearray()
        self.doc = dict(asset={"version":"2.0"},scene=0,scenes=[{"nodes":[]}],nodes=[],meshes=[],accessors=[],bufferViews=[])
        self.entries = {}

    def array(self, values):
        data = values.astype("<f4")
        view = self.doc["bufferViews"]
        view.append(dict(buffer=0,byteOffset=len(self.blob),byteLength=data.nbytes))
        self.blob.extend(data.tobytes())
        self.doc["accessors"].append(dict(bufferView=len(view)-1,componentType=5126,count=len(data),
            type="VEC"+str(data.shape[1]),min=data.min(0).tolist(),max=data.max(0).tolist()))
        return len(view)-1

    def add(self,key,parts,uvs,atlas):
        for i,part in enumerate(parts):
            if len(part)>7 and part[7]:
                continue  # deformable mouth retains source vertex order at runtime
            name = f"{key}_{i+1:02}"
            points = np.frombuffer(decode(part[3]),"<i2").reshape(-1,3)/4096
            faces = np.frombuffer(decode(part[4]),dtype=[("tri","<u2",3),("color","u1")])
            assert 0<len(faces)<=20000,(name,len(faces))
            ids = faces["tri"].flatten()
            xyz = points[ids]
            center = (xyz.min(0)+xyz.max(0))/2
            attr = {"POSITION":self.array((xyz-center)*.28)}
            if len(part)>5 and part[5]:
                normals = np.frombuffer(decode(part[5]),"i1").reshape(-1,3)
                attr["NORMAL"] = self.array(normals/np.maximum(1,np.linalg.norm(normals,axis=1,keepdims=True)))
            if uvs:
                tex = np.frombuffer(decode(uvs[i]),"<u2").reshape(-1,2)/65535
            else:
                if len(part)>6 and part[6]:
                    colors = np.frombuffer(decode(part[6]),"u1").reshape(-1,3)[ids].reshape(-1,3,3).mean(1)
                else:
                    colors = np.array([list(bytes.fromhex(c)) for c in part[2]])[faces["color"]]
                q = np.rint(colors/17).astype(int) @ [256,16,1]
                tex = (np.column_stack((q%64,q//64)).repeat(3,0)+np.tile([[.3,.3],[.7,.3],[.5,.7]],(len(q),1)))/64
            assert len(tex)==len(xyz)
            attr["TEXCOORD_0"] = self.array(tex)
            n = len(self.doc["nodes"])
            self.doc["nodes"].append(dict(mesh=n,name=name))
            self.doc["scenes"][0]["nodes"].append(n)
            self.doc["meshes"].append(dict(name=name,primitives=[dict(attributes=attr)]))
            self.entries[name]=[part[0],center.tolist(),np.ptp(xyz,axis=0).tolist(),part[1],atlas,len(faces)]

    def save(self,name):
        self.doc["buffers"]=[dict(byteLength=len(self.blob))]
        data=json.dumps(self.doc,separators=(",",":")).encode()
        data+=b" "*(-len(data)%4)
        with (out/(name+".glb")).open("wb") as f:
            f.write(struct.pack("<4sIIII",b"glTF",2,28+len(data)+len(self.blob),len(data),0x4e4f534a))
            f.write(data)
            f.write(struct.pack("<II",len(self.blob),0x004e4942))
            f.write(self.blob)
        print(name,len(self.entries),len(self.blob),flush=True)
        registry.update(self.entries)

registry={}
palette=Image.new("RGB",(64,64))
palette.putdata([(k//256*17,k//16%16*17,k%16*17) for k in range(4096)])
palette.resize((512,512),Image.Resampling.NEAREST).save(out/"Swatches.png")
names=dict(re.findall(r'\[(\d+)\] = "(\w+)"',Path("shared/Sculpt.luau").read_text()))
lib=Library()
for f in sorted(root.glob("[0-9]*.txt"),key=lambda f:int(f.stem)):
    key=f.stem
    if key in ("7","8","10"):
        name = names[key]
        registry.update(json.loads((out/name/"parts.json").read_text()))
        portrait=Image.open(out/name/f"Pet{key}.png")
        pages["Portrait0"].paste(portrait,((int(key)-6)*192,192))
        pages["Portrait0"].save(out/"Portrait0.png")
        Image.open(out/name/(name+".png")).save(out/(name+".png"))
        continue
    raw=f.read_text()
    parts=json.loads(inflate(raw[2:]) if raw.startswith("Z:") else raw)
    atlas=names.get(key,"Swatches")
    uv=None
    if atlas!="Swatches":
        pixels=inflate("".join(x.read_text() for x in sorted(root.glob(atlas+"[0-9]*.txt"))))
        edge=int((len(pixels)//4)**.5)
        image(atlas,(edge,edge),pixels)
        uv=json.loads((root/(atlas+"UV.txt")).read_text())
    lib.add("Pet"+key,parts,uv,atlas)
    if len(lib.blob)>12000000 or key=="5":
        lib.save("Roster"+key)
        lib=Library()
if lib.entries: lib.save("RosterLast")
for prefix in ["Mill","Fence","Plaza"]:
    lib=Library()
    for f in sorted(Path("shared/PlazaMeshes").glob("*.luau") if prefix=="Plaza" else root.glob(prefix+"*.txt")):
        raw=f.read_text()
        parts=json.loads(raw.split("return ",1)[1].replace("{","[").replace("}","]") if prefix=="Plaza" else inflate(raw))
        if len(lib.blob)>12000000:
            lib.save(prefix+f.stem)
            lib=Library()
        lib.add(f.stem,parts,None,"Swatches")
    lib.save(prefix)
(out/"manifest.json").write_text(json.dumps(registry))
