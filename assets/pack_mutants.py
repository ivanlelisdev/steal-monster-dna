"""Bake evaluated Blender modules into compact client-side geometry for Studio."""
from pathlib import Path
import base64,json,struct
import bpy
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out/"Mutants.blend"))
scene=bpy.context.scene
for ob in scene.objects:
    if ob.type=="MESH" and len(ob.data.vertices)>36:
        mod=ob.modifiers.new("Mobile","DECIMATE")
        mod.ratio=.21 if len(ob.data.vertices)>100 else .39
graph=bpy.context.evaluated_depsgraph_get()
def game(v):
    return (-v.x,v.z,v.y)
def encode(data):
    return base64.b64encode(data).decode()
def pack(root):
    # Ignore the presentation transform. Use the same scale on all joints.
    inv=root.matrix_world.inverted()
    bodies={}
    for joint in root.children:
        name=joint.name.split(".")[1]
        if name=="Horns": name="Head"
        if name.startswith("Tendril"): name="Body"
        if name=="Canopy": name="Back"
        bodies.setdefault(name,[]).extend(joint.children)
    result=[]
    for name,children in bodies.items():
        vertices=bytearray()
        faces=bytearray()
        palette=[]
        pivot=root.children[0].location
        if not children:continue
        for o in children:
            if o.parent.name.split(".")[1]==name:pivot=o.parent.location
            evaluated=o.evaluated_get(graph)
            data=evaluated.data
            data.calc_loop_triangles()
            matrix=inv@evaluated.matrix_world
            base=len(vertices)//6
            for v in data.vertices:
                point=game(matrix@v.co)
                vertices.extend(struct.pack("<hhh",*(round(x*4096) for x in point)))
            color=data.materials[0].name
            if color not in palette:palette.append(color)
            for f in data.loop_triangles:
                faces.extend(struct.pack("<HHHB",*(base+i for i in f.vertices),palette.index(color)))
        assert len(faces)//7<=20000 and len(vertices)//6<=60000
        result.append([name,game(pivot),palette,encode(vertices),encode(faces)])
    assert any(p[0]=="Head" for p in result)
    return result
folder=out.parent/"shared"/"Geometry"
folder.mkdir(exist_ok=True)
for root in scene.objects:
    if root.parent: continue
    idx=root["species"]
    if idx in (1, 2, 3, 4, 6, 11, 14, 15, 17, 22, 26, 28, 29, 31, 32, 33, 34, 35, 36, 37, 38):
        continue  # Dedicated sources and joint layouts below.
    path=folder/(str(idx)+".txt")
    print(idx,root.name)
    path.write_text(json.dumps(pack(root),separators=(',',':')),encoding="ascii")
import pack_spriglet
import pack_gorilla
pack_gorilla.export(31)
pack_gorilla.export(36)
import pack_colossus
import pack_frost
import pack_sunmane
import pack_flurry
import pack_ram
import pack_dragon
import pack_behemoth
import pack_toxin
import pack_pyro
import pack_abyss
import pack_glacier
import pack_skybeak
import pack_skyfang
import pack_heavy
assert all((folder/f"{i}.txt").is_file() for i in range(1, 42))
