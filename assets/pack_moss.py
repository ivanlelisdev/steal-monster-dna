"""Bake the editable Moss Kong v02 into the six existing client modules."""
from collections import defaultdict
from pathlib import Path
import json, struct, bpy, zstandard
from mathutils import Vector
from pack_sculpt import encode

root = Path(__file__).resolve().parent
assert bpy.app.background
bpy.ops.wm.open_mainfile(filepath=str(root/'MossKong/v02/source/MossKong_Master.blend'))
objs = [o for o in bpy.context.scene.objects if o.type=='MESH' and not o.hide_render]
for o in objs:
    for m in list(o.modifiers):
        if m.type=='BEVEL':
            if o.name.startswith(('Cuff tile','Knuckle','Bracer','Mantle','Crest','Brow','Elbow','Haunch','Thumb','Deltoid','Leaf diamond')):
                m.segments=1
            else:
                o.modifiers.remove(m)
dg=bpy.context.evaluated_depsgraph_get()
modules=defaultdict(lambda:[bytearray() for _ in range(4)])
anchors={'Body':'Thorax','Head':'Cranium','Arm':'Deltoid','':'Haunch'}
def axes(p):return Vector((-p.x,p.z,p.y))
scale=3.98/max((o.matrix_world@v.co).z for o in objs for v in o.evaluated_get(dg).data.vertices)
for o in objs:
    me=o.evaluated_get(dg).data
    group='Body'
    if o.name.startswith(('Haunch','Heel','Toe')):group=''
    elif o.name.startswith(('Deltoid','Triceps','Elbow','Knuckle','Grip','Thumb','Bracer','Cuff tile')):group='Arm'
    elif o.users_collection[0].name.startswith(('02','04')):group='Head'
    points=[axes(o.matrix_world@v.co)*scale for v in me.vertices]
    coords=[Vector(tuple(round(x*4096) for x in p)) for p in points]
    bottom=min(p.y for p in points)
    height=max(p.y for p in points)-bottom
    normal=o.matrix_world.to_3x3().inverted().transposed()
    corners=me.corner_normals
    ids={}
    for f in me.loop_triangles:
        a,b,c=[coords[i] for i in f.vertices]
        if not (b-a).cross(c-a).length_squared:continue
        label=group
        if group in ('','Arm'):
            assert a.x*b.x>0 and a.x*c.x>0,o.name
            label+='Left' if a.x>0 else 'Right'
        pts,tris,norm,rgb=modules[label]
        mat=me.materials[f.material_index]
        base=mat.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        face=[]
        for i,j in zip(f.vertices,f.loops):
            key=(i,f.material_index)
            if key not in ids:
                ids[key]=len(pts)//6
                pts.extend(struct.pack('<hhh',*map(int,coords[i])))
                t=(points[i].y-bottom)/height
                color=base.links[0].from_node.color_ramp.evaluate(t) if base.links else base.default_value
                gain=(1.16,1.1,1.03)
                if mat.name in ('Sandstone','Cashew'):gain=(1.12,.96,.84)
                elif mat.name.startswith(('Walnut','Chest','Cocoa','Sienna')):gain=(1.27,1.20,1.08)
                rgb.extend(round(min(1,x**(1/2.2)*k)*255) for x,k in zip(color,gain))
            face.append(ids[key])
            n=axes(normal@corners[j].vector).normalized()
            assert n.length>.99
            norm.extend(struct.pack('bbb',*(round(x*127) for x in n)))
        tris.extend(struct.pack('<HHHB',*face,0))
parts=[]
for label,(pts,tris,norm,rgb) in modules.items():
    p=axes(bpy.data.objects[anchors[label.replace('Left','').replace('Right','')]].location)*scale
    if label.endswith('Left'):p.x*=-1
    assert 0<len(tris)//7<=20000 and len(pts)==2*len(rgb) and len(norm)*7==len(tris)*9
    print(label,len(tris)//7,tuple(p))
    if label.endswith('Left'):
        contact=[(z/4096-p.z,y/4096) for x,y,z in struct.iter_unpack('<hhh',pts)]
        print('floor',sorted({max(contact,key=lambda v:v[0]*a-v[1]) for a in [-.16,-.08,0,.08,.16]}))
    parts.append([label,list(p),['FFFFFF'],*map(encode,(pts,tris,norm,rgb))])
assert len(parts)==6
blob='Z:'+encode(zstandard.ZstdCompressor(level=15).compress(json.dumps(parts,separators=(',',':')).encode()))
assert len(blob)<900000
(root.parent/'shared/Geometry/2.txt').write_text(blob,encoding='ascii')
