"""Bake the two-clover master to Roblox Sculpt format without editing the source."""
from collections import defaultdict
from pathlib import Path
import json, struct, bpy, zstandard
from mathutils import Vector
from pack_sculpt import encode

root = Path(__file__).resolve().parent
assert bpy.app.background
bpy.ops.wm.open_mainfile(filepath=str(root/'Clovercap/v01/Clovercap_Master.blend'))
objects = [o for o in bpy.context.scene.objects if o.type in {'MESH','CURVE'} and not o.hide_render and not o.is_shadow_catcher]
assert len([o for o in objects if 'Leaf ' in o.name]) == 8
assert any(o.name=='Stem' and o.type=='CURVE' for o in objects)
pivots = dict(Head=(0,-40,139), Body=(0,0,85), Back=(88,-108,65), Right=(83,-55,61),
              Left=(-83,-53,65), RearLeft=(-94,36,62), RearRight=(94,36,62))
def group(o):
    n=o.name
    if o.type=='CURVE' or o.users_collection[0].name.startswith('06'):return 'Back'
    if n.startswith(('Palm','Curl','Thumb','Holding')):return 'Right'
    if n.startswith(('Planted','Fore pad','Free shoulder')) or n.startswith('Spring tile') and o.location.y < -100:return 'Left'
    if n.startswith(('Haunch','Fold','Hock','Rear pad','Spring tile')):
        return 'RearLeft' if o.location.x < 0 else 'RearRight'
    return 'Body' if n.startswith('Spine') else 'Head'

def axes(p):return Vector((-p.x,p.z,p.y))
dg=bpy.context.evaluated_depsgraph_get()
scale=3.8/max((o.matrix_world@v.co).z for o in objects if o.type=='MESH' for v in o.evaluated_get(dg).data.vertices)
for o in objects:
    if o.type=='CURVE':
        o.data.bevel_resolution=2
        o.data.resolution_u=6
        continue
    target=280
    if 'Leaf ' in o.name:target=960
    elif o.name.startswith(('Pupil','Iris','Socket','Lid')):target=690
    elif o.name.startswith('Reflection'):target=340
    elif o.name.startswith(('Upper lip','Throat','Spine')):target=1450
    elif o.name.startswith(('Haunch','Orbital','Planted')):target=590
    elif o.name.startswith(('Naris','Spring tile')):target=120
    total=len(o.evaluated_get(dg).data.loop_triangles)
    o.modifiers.new('Game reduction','DECIMATE').ratio=min(1,target/total)
bpy.context.view_layer.update()
modules=defaultdict(lambda:[bytearray() for _ in range(4)])
for o in objects:
    pts,tris,norm,rgb=modules[group(o)]
    me=o.evaluated_get(dg).to_mesh()
    points=[axes(o.matrix_world@v.co)*scale for v in me.vertices]
    bottom=min(v.co.z for v in me.vertices)
    height=max(v.co.z for v in me.vertices)-bottom
    if o.name.startswith(('Rear pad','Fore pad','Stem heel')):
        floor=min(p.y for p in points)
        for p in points:p.y-=floor
    coords=[Vector(tuple(round(x*4096) for x in p)) for p in points]
    normal=o.matrix_world.to_3x3().inverted().transposed()
    leaf='Leaf ' in o.name
    if leaf:
        ramps=[m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].links[0].from_node.color_ramp for m in me.materials]
    ids={}
    for f in me.loop_triangles:
        a,b,c=[coords[i] for i in f.vertices]
        if not (b-a).cross(c-a).length_squared:continue
        mat=me.materials[f.material_index]
        base=mat.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        face=[]
        for i,j in zip(f.vertices,f.loops):
            key=i if leaf else (i,f.material_index)
            if key not in ids:
                ids[key]=len(pts)//6
                pts.extend(struct.pack('<hhh',*map(int,coords[i])))
                if leaf:
                    # Blend across the bevel, so reduced triangles don't create a sawtooth rim.
                    t=me.uv_layers.active.data[j].uv.y
                    up=me.vertices[i].normal.dot(Vector((.29,-.57,1)).normalized())
                    color=Vector(ramps[int(up<0)].evaluate(t)).lerp(Vector(ramps[2].evaluate(t)),max(0,1-abs(up)*2.4)*.63)
                else:
                    t=(me.vertices[i].co.z-bottom)/height
                    color=base.links[0].from_node.color_ramp.evaluate(t) if base.links else base.default_value
                gain=(1.18,.94,.80) if mat.name in ('Butter','Vanilla') else (1.13,1.07,1.02)
                if mat.name in ('Tongue','Coral','Plum'):gain=(1.33,1.18,1.1)
                rgb.extend(round(min(1,x**(1/2.2)*k)*255) for x,k in zip(color,gain))
            face.append(ids[key])
            n=axes(normal@me.corner_normals[j].vector).normalized()
            assert n.length>.99
            norm.extend(struct.pack('bbb',*(round(x*127) for x in n)))
        tris.extend(struct.pack('<HHHB',*face,0))
    o.evaluated_get(dg).to_mesh_clear()
assert modules.keys()==pivots.keys()
parts=[]
for label,(pts,tris,norm,rgb) in modules.items():
    p=axes(Vector(pivots[label]))*scale
    assert 0<len(tris)//7<=20000 and len(pts)==2*len(rgb) and len(norm)*7==len(tris)*9
    print(label,len(tris)//7,min(y for x,y,z in struct.iter_unpack('<hhh',pts))/4096)
    parts.append([label,list(p),['FFFFFF'],*map(encode,(pts,tris,norm,rgb))])
blob='Z:'+encode(zstandard.ZstdCompressor(level=15).compress(json.dumps(parts,separators=(',',':')).encode()))
assert len(blob)<900000
(root.parent/'shared/Geometry/3.txt').write_text(blob,encoding='ascii')
