"""Build the editable Helix Field Station scene with Blender 4.3 Python."""
import json, math, subprocess, sys
from pathlib import Path
from functools import lru_cache
import bpy, bmesh
from mathutils import Matrix, Euler
from math import sin, cos, pi, radians

here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
basis=Matrix.Rotation(pi/2,3,'X')
def linear(x):
    x=int(x,16)/255
    return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4

@lru_cache(None)
def paint(hexcode,finish):
    m=bpy.data.materials.new(hexcode+' '+finish)
    m.diffuse_color=tuple(linear(hexcode[i:i+2]) for i in (0,2,4))+(.42 if finish=='glass' else 1,)
    m.roughness=.34
    return m

@lru_cache(None)
def mesh(shape,hexcode,finish,dimensions):
    bm=bmesh.new()
    if shape=='box':
        bmesh.ops.create_cube(bm,size=1)
        if dimensions:
            w,h,d=dimensions
            bmesh.ops.scale(bm,vec=dimensions,verts=list(bm.verts))
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(.06,min(dimensions)*.09),segments=1,affect='EDGES')
            if finish=='studs' and w*d<=240:
                for i in range(int(w)):
                    for j in range(int(d)):
                        center=(i-(int(w)-1)/2,h/2+.035,j-(int(d)-1)/2)
                        mat=Matrix.Translation(center) @ Matrix.Diagonal((.52,.08,.52,1))
                        bmesh.ops.create_cube(bm,size=1,matrix=mat)
            bmesh.ops.scale(bm,vec=(1/w,1/h,1/d),verts=list(bm.verts))
        else:
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.022,segments=1,affect='EDGES')
    elif shape=='ball':
        bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.5)
    elif shape=='cylinder':
        bmesh.ops.create_cone(bm,segments=16,radius1=.5,radius2=.5,depth=1,cap_ends=True,matrix=Matrix.Rotation(pi/2,4,'Y'))
    elif shape=='wedge':
        verts=[bm.verts.new((x,y,z)) for x in (-.5,.5) for y,z in ((-.5,-.5),(-.5,.5),(.5,.5))]
        for f in ((0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)):
            bm.faces.new([verts[i] for i in f])
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    else:
        raise ValueError(shape)
    data=bpy.data.meshes.new(shape)
    bm.to_mesh(data)
    bm.free()
    data.materials.append(paint(hexcode,finish))
    return data

@lru_cache(None)
def layer(group):
    coll=bpy.data.collections.new(group)
    bpy.context.scene.collection.children.link(coll)
    return coll

def box(group,x,y,z,w,h,d,color,rx=0,ry=0,rz=0,shape='box',material='plastic',solid=False):
    assert min(w,h,d)>0 and len(color)==6 and material in ('glow','studs','glass','plastic'),(group,w,h,d,color,material)
    dimensions=(w,h,d) if shape=='box' and (material=='studs' or max(w,h,d)>12) else None
    obj=bpy.data.objects.new(group+' '+shape,mesh(shape,color,material,dimensions))
    obj.location=(x,-z,y)
    obj.rotation_mode='QUATERNION'
    obj.rotation_quaternion=(basis @ Euler(tuple(map(radians,(rx,ry,rz))),'ZYX').to_matrix()).to_quaternion()
    obj.scale=(w,h,d)
    obj['geometry']=shape
    obj['solid']=solid
    layer(group).objects.link(obj)

def export():
    bpy.context.view_layer.update()
    groups={}
    for obj in bpy.context.scene.objects:
        if 'geometry' not in obj: continue
        group=obj.users_collection[0].name
        mat=obj.active_material
        color=''.join('%02x'%round(255*(12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055)) for x in mat.diffuse_color[:3])
        transform=basis.transposed().to_4x4() @ obj.matrix_world
        pos,rot,size=transform.decompose()
        assert min(size)>0,obj.name
        values=[*pos,*size,*(x for row in rot.to_matrix() for x in row)]
        groups.setdefault(group,[]).append([obj['geometry'],color,mat.name.split()[1],bool(obj['solid']),*(round(x,6) for x in values)])
    path=here/'Island.json'
    path.write_text(json.dumps(groups,separators=(',',':')))
    subprocess.run(['lune','run','assets/pack'],cwd=here.parent,check=True)
    path.unlink()
    print({k:len(v) for k,v in groups.items()},flush=True)

if __name__=='__main__':
    if '--repack' in sys.argv:
        bpy.ops.wm.open_mainfile(filepath=str(here/'Island.blend'))
    else:
        import grounds, biomes, shops
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version=0
        grounds.build(box,biomes.oak)
        shops.build(box)
        biomes.build(box)
        scene=bpy.context.scene
        scene.world=bpy.data.worlds.new('Sky')
        scene.world.color=(.5,.73,1)
        light=bpy.data.lights.new('Afternoon','SUN')
        light.energy=3.2
        light.angle=.12
        sun=bpy.data.objects.new('Sun',light)
        scene.collection.objects.link(sun)
        sun.rotation_euler=(.6,-.36,-.25)
        camera=bpy.data.cameras.new('Field Station')
        camera.lens=32
        scene.camera=bpy.data.objects.new('Plaza view',camera)
        scene.collection.objects.link(scene.camera)
        scene.camera.location=(36,-74,35)
        from mathutils import Vector
        scene.camera.rotation_euler=(Vector((78,-10,8))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
        scene.render.engine='CYCLES'
        scene.cycles.samples=4
        scene.render.resolution_x=1100
        scene.render.resolution_y=650
        scene.render.filepath='//BlenderMarket.png'
        for screen in bpy.data.screens:
            for area in screen.areas:
                if area.type=='VIEW_3D':
                    view=area.spaces.active
                    view.shading.color_type='MATERIAL'
                    view.overlay.show_overlays=False
                    view.region_3d.view_location=(0,-34,0)
                    view.region_3d.view_distance=175
                    view.clip_end=3000
        bpy.ops.wm.save_as_mainfile(filepath=str(here/'Island.blend'),compress=True)
    export()
    if '--render' in sys.argv:
        bpy.ops.render.render(write_still=True)
