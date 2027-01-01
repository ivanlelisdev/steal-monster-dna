"""Run in background Blender 5.3, passing level numbers after --."""
import bpy as b
import sys, json, hashlib
from pathlib import Path
from collections import defaultdict
from mathutils import Vector

root=Path(__file__).resolve().parent
out=root/'exports'
out.mkdir(exist_ok=True)

def module(name,x,y,z,n):
    # Use a single repeatable eight-stud bay and its post.
    post=-22 if n==1 else -24
    if z<.16 and name.startswith('Plate'):return
    if name in ('Rail','Rail clamp','Hex lock') and not -22<x<-14:return
    if min(abs(x-post-8),abs(x-post+8))<1.99 and name not in ('Rail08','Rail','Rail clamp','Hex lock'):return
    if name.startswith('Far') or name in ('Studs','Set','Sparks') or abs(y)>8 or abs(x)>34:
        return
    if name in ('GateL','GateR','Arch'):return 'Entry',0
    if x<-10.2:
        if abs(x-post)<1.99 and name not in ('Rail08','Rail','Rail clamp','Hex lock'):return 'Post',post
        if post+.1<x<post+7.9:return 'Span',post+4
        return
    if x<10.15:return 'Entry',0
    tube=name in ('Tube','Reactor casing','Sight glass','Sightglass','DNA','Helix','Links','Bubbles and links','Back reflector','Reflection','Rim','Glass edge','Lid bolt','Top catch')
    if tube or (abs(x-20)<6.6 and z>3.7 and (y>-3.8 or z>7)):
        if x<20:return 'Chamber',16.5
        return
    if name not in ('Dock2','Dock') and abs(x-20)<2.64 and y<-2.5:
        return 'Console',20
    if abs(x-20)>6.61 and z>1.6:
        return ('Left' if x<20 else 'Right'),20
    return 'Dock',20

def export(n):
    src=root.parent/'v04'/f'L{n:02}.blend'
    b.ops.wm.open_mainfile(filepath=str(src))
    s=b.context.scene
    groups=defaultdict(list)
    origin=0 if n==1 else -24
    for o in s.objects:
        if o.hide_render or o.type not in ('CURVE','MESH') or o.users_collection[0].name.startswith('04'):continue
        for mod in o.modifiers:
            if mod.type=='BEVEL':mod.segments=min(2,mod.segments)
        if o.type=="CURVE":
            o.data.bevel_resolution=min(o.data.bevel_resolution,1)
            o.data.resolution_u=min(o.data.resolution_u,6)
    b.context.view_layer.update()
    graph=b.context.evaluated_depsgraph_get()
    colors=[]
    for o in list(s.objects):
        if o.hide_render or o.type not in ('CURVE','MESH') or o.users_collection[0].name.startswith('04'):continue
        name=o.name.split('.')[0]
        obj=o.evaluated_get(graph)
        center=obj.matrix_world@(sum(map(Vector,obj.bound_box),Vector())/8)
        center.y-=origin
        key=module(name,*center,n)
        if key and key[0]=='Console' and obj.dimensions.x>6.5:key=('Dock',20)
        if not key:continue
        label,pivot=key
        m=obj.to_mesh()
        m.transform(obj.matrix_world)
        m.calc_loop_triangles()
        pts=[tuple(v.co-Vector((pivot,origin,0))) for v in m.vertices]
        for face in m.loop_triangles:
            mat=m.materials[face.material_index] if m.materials else None
            rgb=tuple(round(c,5) for c in mat.diffuse_color[:3]) if mat else (.6,)*3
            if rgb not in colors:colors.append(rgb)
            mode='Lens' if name in ('Sight glass','Sightglass') else 'Glow' if mat and mat.name.split('.')[0] in ('Bio','Pulse','Light','Glow') else 'Shell'
            if face.area>1e-8:groups[label,mode].append((tuple(pts[i] for i in face.vertices),colors.index(rgb),face.use_smooth))
        obj.to_mesh_clear()
    b.ops.wm.read_factory_settings(use_empty=True)
    assert len(colors)<=256
    image=b.data.images.new('Palette',256,256)
    image.colorspace_settings.name='Non-Color'
    pixels=[]
    for y in range(256):
        for x in range(256):
            i=y//16*16+x//16
            pixels.extend([*(min(1,c**(1/2.2)) for c in colors[i%len(colors)]),1])
    image.pixels[:]=pixels
    image.filepath_raw=str(out/f'L{n:02}.png')
    image.file_format='PNG'
    image.save()
    image.colorspace_settings.name='sRGB'
    image.reload()
    mat=b.data.materials.new('Paint')
    mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image=image
    mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes['Principled BSDF'].inputs[0])
    data={}
    for (label,mode),tris in groups.items():
        for part in range(0,len(tris),18500):
            key=f'L{n:02}_{label}_{mode}_{part//18500}'
            mesh=b.data.meshes.new(key)
            chunk=tris[part:part+18500]
            indices={}
            faces=[tuple(indices.setdefault(v,len(indices)) for v in tri) for tri,i,smooth in chunk]
            mesh.from_pydata(list(indices),[],faces)
            mesh.update()
            uv=mesh.uv_layers.new()
            for p,(_,i,smooth) in zip(mesh.polygons,chunk):
                p.use_smooth=smooth
                for j in p.loop_indices:uv.data[j].uv=((i%16+.5)/16,(i//16+.5)/16)
            mesh.materials.append(mat)
            ob=b.data.objects.new(key,mesh)
            b.context.scene.collection.objects.link(ob)
            b.context.view_layer.update()
            center=sum(map(Vector,ob.bound_box),Vector())/8
            data[key]=dict(center=list(center),size=list(ob.dimensions),triangles=len(chunk))
    path=out/f'L{n:02}.glb'
    b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_animations=False)
    b.ops.wm.read_factory_settings(use_empty=True)
    b.ops.import_scene.gltf(filepath=str(path))
    for key,item in data.items():
        ob=b.data.objects[key]
        print(key,len(ob.data.loop_triangles),item['triangles'],list(ob.dimensions),flush=True)
        assert ob.data.uv_layers.active and 0<len(ob.data.loop_triangles)<=item['triangles']<=20000
        item['importedTriangles']=len(ob.data.loop_triangles)
        assert max(abs(a-c) for a,c in zip(item['size'],ob.dimensions))<.01
    assert {k.split('_')[1] for k in data}>={'Chamber','Entry','Span','Post','Dock','Console'}
    path.with_suffix('.json').write_text(json.dumps(dict(parts=data,source=hashlib.sha256(src.read_bytes()).hexdigest(),sha256=hashlib.sha256(path.read_bytes()).hexdigest()),indent=2))
    print('Checked',n,len(data),flush=True)

for level in sys.argv[sys.argv.index('--')+1:]:export(int(level))
