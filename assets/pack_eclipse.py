"""Bake the two editable bat masters directly to the game's PackedMesh format."""
from collections import defaultdict
import json, struct
from pathlib import Path
import bpy
from mathutils import Vector
import numpy as np
from PIL import Image
import zstandard
from pack_sculpt import encode

assets = Path(__file__).resolve().parent
dest = assets.parent / "shared/Geometry"


def part(o):
    if o.users_collection[0].name.startswith("03"): return "Wing"
    if not o.users_collection[0].name.startswith("01"): return "Head"
    if o.name.startswith(("Fore", "Deltoid")): return ""
    if o.name.startswith(("Hind ", "Thigh", "Hock")) and o.name != "Hind fins": return "Rear"
    return "Tail" if o.name.startswith("Tail ") else "Body"


def tile(mat):
    tree = mat.node_tree
    shader = tree.nodes["Principled BSDF"]
    images = [n.image for n in tree.nodes if n.type == "TEX_IMAGE"]
    em = shader.inputs["Emission Strength"]
    if images:
        assert images[0].colorspace_settings.name == "sRGB"
        color, glow = (np.asarray(i.pixels[:]).reshape(512,512,4)[:,:,:3] for i in images)
        color = color ** 2.2
        glow = glow * em.links[0].from_node.inputs[1].default_value
    else:
        base = shader.inputs["Base Color"]
        if base.links:
            ramp = base.links[0].from_node.color_ramp
            color = np.array([ramp.evaluate(i/319)[:3] for i in range(320)])[None,:,:]
        else:
            color = np.tile(base.default_value[:3], (1,320,1))
        glow = em.default_value
    # A shared diffuse image must carry the soft emission even in viewport previews.
    lit = color * (1 + glow)
    lit /= np.maximum(1,lit.max(axis=2,keepdims=True))
    # Studio's slate lighting shifts dark violets toward navy. Lift the lower
    # tones with a soft shoulder so the ivory and white glints stay neutral.
    rgb = lit ** (1/2.2)
    rgb += rgb * (1 - rgb**2) * np.array([.36,.22,.23])
    return np.rint(255 * rgb.clip(0,1)).astype('uint8')


def pack(idx, name, height, pivots):
    assert bpy.app.background
    bpy.ops.wm.open_mainfile(filepath=str(assets/name/"v01/source"/(name+"_Master.blend")))
    objects = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render]
    for o in objects:
        for m in list(o.modifiers):
            if m.type == 'BEVEL': o.modifiers.remove(m)
    graph = bpy.context.evaluated_depsgraph_get()
    meshes = [(o,o.evaluated_get(graph).data) for o in objects]
    scale = height / max((o.matrix_world @ v.co).z for o,me in meshes for v in me.vertices)
    atlas = np.full((1024,1024,4),255,'uint8')
    slots = {}
    image_count = ramp_count = 0
    for o,me in meshes:
        for m in me.materials:
            if m in slots: continue
            tex = tile(m)
            if len(tex)>1:
                x,y = image_count%3*340+8, image_count//3*340+8
                image_count += 1
                tex = np.asarray(Image.fromarray(tex).resize((320,320),Image.Resampling.LANCZOS))
                pad = 7
            else:
                x,y = 688,686+12*ramp_count
                ramp_count += 1
                pad = 5
            assert image_count<=8 and ramp_count<=28
            atlas[y-pad:y+len(tex)+pad,x-pad:x+320+pad,:3] = np.pad(tex,((pad,pad),(pad,pad),(0,0)),mode='edge')
            slots[m] = (x,y,len(tex)>1)
    chunks = defaultdict(lambda:[bytearray() for _ in range(5)])
    for o,me in meshes:
        world = o.matrix_world
        normal = world.to_3x3().inverted().transposed()
        coords = [world @ v.co for v in me.vertices]
        packed = [Vector(tuple(round(c*4096*scale) for c in (-p.x,p.z,p.y))) for p in coords]
        seen = set()
        bottom = min(p.z for p in coords)
        span = max(p.z for p in coords)-bottom
        ids = {}
        key = part(o)
        corners = me.corner_normals
        web = o.name.startswith("Web ")
        if web: assert len(coords)==3300
        for tri in me.loop_triangles:
            vs = list(tri.vertices)
            if web:
                # Sample every second original grid line on both skins and their closed rim.
                vs = [i-(i//25%33%2)*25-i%25%2 for i in vs]
                if len(set(vs))<3: continue
            # Tiny mouth booleans and coincident loft poles can collapse at 1/4096 stud.
            a,b,c = (packed[i] for i in vs)
            signature = tuple(sorted(vs))
            if not (b-a).cross(c-a).length_squared or signature in seen: continue
            seen.add(signature)
            label = key
            if key in ("Wing", "", "Rear"):
                assert all(coords[i].x>0 for i in vs) or all(coords[i].x<0 for i in vs), o.name
                label += "Right" if coords[vs[0]].x<0 else "Left"
            pts,faces,norm,color,uv = chunks[label]
            x,y,textured = slots[me.materials[tri.material_index]]
            face = []
            for i,li in zip(vs,tri.loops):
                p = coords[i]
                if web:
                    u,v = (i//25%33)/32,(i%25)/24
                elif textured:
                    u,v = me.uv_layers.active.data[li].uv
                elif o.name == "Saber":
                    # Approximate the master's view-dependent blush with a pale central ridge.
                    u,v = .68*(1-abs(me.vertices[i].normal.y)),0
                else:
                    u,v = (p.z-bottom)/span,0
                a,b = x+319*u,y+319*v
                if i not in ids:
                    ids[i] = len(pts)//6
                    pts.extend(struct.pack('<hhh',*map(int,packed[i])))
                    color.extend(atlas[round(b),round(a),:3].tobytes())
                face.append(ids[i])
                uv.extend(struct.pack('<HH',round((a+.5)*65535/1024),round((b+.5)*65535/1024)))
                n = (normal @ (me.vertices[i].normal if web else corners[li].vector)).normalized()
                norm.extend(struct.pack('bbb',*(round(c*127) for c in (-n.x,n.z,n.y))))
            faces.extend(struct.pack('<HHHB',*face,0))
    parts,uvs = [],[]
    for key,(pts,faces,norm,color,uv) in chunks.items():
        pivot = pivots[key.replace("Left","").replace("Right","")]
        side = -1 if key.endswith("Left") else 1
        pivot = [pivot[0]*side*scale,pivot[1]*scale,pivot[2]*scale]
        count = len(faces)//7
        assert 0<count<=20000 and len(uv)==12*count and len(norm)==9*count
        assert len(pts)==2*len(color)
        parts.append([key,pivot,["FFFFFF"],*map(encode,[pts,faces,norm,color])])
        uvs.append(encode(uv))
        print(name,key,count,[round(c,3) for c in pivot],flush=True)
    assert len(parts)==(5 if idx==28 else 9)
    def write(key,value):
        assert len(value)<900000
        (dest/f"{key}.txt").write_text(value,encoding="ascii")
    compressed = zstandard.ZstdCompressor(level=12)
    data = json.dumps(parts,separators=(",",":"))
    if len(data)>850000: data="Z:"+encode(compressed.compress(data.encode()))
    write(idx,data)
    write(name+"UV",json.dumps(uvs,separators=(",",":")))
    image = encode(compressed.compress(atlas.tobytes()))
    print(name,len(data),len(image))
    write(name+"1",image)


if __name__=="__main__":
    pack(28,"NeonBat",2.514,{"Body":(0,.39,.02),"Head":(0,.48,-.06),"Tail":(0,.321,.114),"Wing":(.087,.498,-.009)})
    pack(44,"Eclipse",3.8,{"Body":(0,.39,0),"Head":(0,.468,-.369),"Tail":(0,.387,.246),"Wing":(.138,.507,-.15),"":(.213,.453,-.168),"Rear":(.198,.399,.231)})
