"""Convert the approved GLB surfaces to the shared Sculpt format using Blender 4.3."""
import json, struct, sys, zstandard
from pathlib import Path
import bpy
import numpy as np
from pack_sculpt import encode

root = Path(__file__).resolve().parent
dest = root.parent / "shared/Geometry"
def write(name, data):
    assert len(data)<900000
    (dest/f"{name}.txt").write_text(data,encoding="ascii")

def pack(idx,name,folder,height,count):
    assert bpy.app.background
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(root/folder/(name+".glb")))
    obj, = [o for o in bpy.context.scene.objects if o.type=="MESH" and o.parent and o.parent.type=="ARMATURE"]
    mesh=obj.data
    assert len(mesh.polygons)==count and len(obj.vertex_groups)==24
    scale=height/max(v.co.z for v in mesh.vertices)
    def axes(p):return (-p.y,p.z,-p.x)
    def pixels(tag):
        im=bpy.data.images[name+"_"+tag]
        a=np.empty(1024*1024*4,np.float32)
        im.pixels.foreach_get(a)
        # This standalone bpy environment returns encoded PNG bytes for sRGB images.
        return a.reshape(1024,1024,4)[::-1,:,:3]**2.2
    # EditableMesh shares one diffuse atlas. Preserve the light falloff in linear space.
    rgba=np.full((1024,1024,4),255,np.uint8)
    color,glow=pixels("Color"),pixels("Glow")
    # Keep hot gradients saturated rather than clipping red and green together.
    lit=color+glow*(.86 if idx==43 else .34)
    lit/=np.maximum(1,lit.max(axis=2,keepdims=True))
    rgba[:,:,:3]=np.rint(lit**(1/2.2)*63)*255/63
    compressed=encode(zstandard.ZstdCompressor(level=15).compress(rgba.tobytes()))
    parts=[];uvs=[]
    keys={"Body":"Spine","Head":"Head","Jaw":"Jaw","Tail":"Tail","Left":"Thigh.L","Right":"Thigh.R"}
    if idx==24:keys.update(ArmLeft="UpperArm.L",ArmRight="UpperArm.R")
    groups={k:[] for k in keys}
    def part(v):
        n=obj.vertex_groups[max(v.groups,key=lambda g:g.weight).group].name
        side="Left" if n.endswith(".L") else "Right"
        if n.startswith(("Foot","Shin","Thigh")):return side
        if n.startswith(("UpperArm","Wrist","Claws")) and idx==24:return "Arm"+side
        if n.startswith("Tail"):return "Tail"
        if n.startswith(("Brow","Head")):return "Head"
        return "Jaw" if n=="Jaw" else "Body"
    # Keep the complete throat lining together across UV seams at the hinge.
    labels=[part(v) for v in mesh.vertices]
    adjacency={}
    points=[tuple(v.co) for v in mesh.vertices]
    throat=set()
    for tri in mesh.polygons:
        corners=[points[i] for i in tri.vertices]
        for p in corners:adjacency.setdefault(p,set()).update(corners)
        if len({labels[i] for i in tri.vertices})>1:throat.update(corners)
    todo=list(throat)
    while todo:
        for p in adjacency[todo.pop()]-throat:
            throat.add(p)
            todo.append(p)
    assert len(throat)<500
    for tri in mesh.polygons:
        names={"Head" if points[i] in throat else labels[i] for i in tri.vertices}
        assert len(names)==1 or names=={"Head","Jaw"}
        groups["Jaw" if "Jaw" in names else names.pop()].append(tri)
    for key,bone in keys.items():
        pivot=axes(obj.parent.data.bones[bone].head_local*scale)
        pts,faces,norm,colors,uv=[bytearray() for _ in range(5)]
        ids={}
        for tri in groups[key]:
            indices=[]
            for li in tri.loop_indices:
                loop=mesh.loops[li];i=loop.vertex_index
                u,v=mesh.uv_layers.active.data[li].uv
                u,v=np.clip((u,1-v),0,1)
                if i not in ids:
                    ids[i]=len(ids)
                    pos=axes(mesh.vertices[i].co*scale)
                    pts.extend(struct.pack("<hhh",*(round(a*4096) for a in pos)))
                    colors.extend(rgba[round(v*1023),round(u*1023),:3].tobytes())
                indices.append(ids[i])
                uv.extend(struct.pack("<HH",round(u*65535),round(v*65535)))
                norm.extend(struct.pack("bbb",*(round(a*127) for a in axes(mesh.corner_normals[li].vector))))
            faces.extend(struct.pack("<HHHB",*indices,0))
        assert faces and len(uv)==12*len(groups[key])
        print(name,key,len(groups[key]),[round(a,3) for a in pivot])
        parts.append([key,pivot,["FFFFFF"],*map(encode,[pts,faces,norm,colors])])
        uvs.append(encode(uv))
    payload=json.dumps(parts,separators=(",",":"))
    if len(payload)>850000:payload="Z:"+encode(zstandard.ZstdCompressor().compress(payload.encode()))
    write(idx,payload)
    write(name+"UV",json.dumps(uvs,separators=(",",":")))
    print(len(compressed))
    split=len(compressed)//8*4
    write(name+"1",compressed[:split]);write(name+"2",compressed[split:])

pack(24,"BlazeRex","BlazeRex/Delivery",3.65,16616)
if "--blaze-only" not in sys.argv:pack(43,"Cryorex","CryorexStudio/PBR/Game",4.05,13724)
