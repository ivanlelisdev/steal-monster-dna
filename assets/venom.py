"""Venom Kong, Blender 4.3. Run with optional render percentage."""
from pathlib import Path
from math import sin, cos, pi
import sys
import bpy
from mathutils import Vector as V

folder = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(folder/'GiantGorillaHero.blend'))
s = bpy.context.scene
O, M = bpy.data.objects, bpy.data.materials
O['GiantGorilla'].name = 'VenomKong'
for o in list(s.objects):
    if o.parent and o.parent.name.startswith('Pauldron') and not o.name.startswith('Armor rivet'):
        bpy.data.objects.remove(o,do_unlink=True)

def tint(mat, code):
    rgb = [(v/255)**2.2 for v in bytes.fromhex(code)]
    mat.diffuse_color = (*rgb,1)
    for n in mat.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            n.inputs['Base Color'].default_value = (*rgb,1)
        if n.type == 'VALTORGB':
            for e,f in zip(n.color_ramp.elements,[.57,1.32]):
                e.color = (*[c*f for c in rgb],1)
    return mat

for name, code in zip('2A163C 412054 592771 713282 482052 803689 622570 49205E 351538 5B206E EBA4F5'.split(),
                      '35212B 51313C 694250 754554 633F4A 855363 603E48 39232C 43242A 709000 FFF39E'.split()):
    tint(M[name],code)
gold = tint(M['91C500'].copy(),'FFAF34')
gold.name = 'Hammered amber'
shader = next(n for n in gold.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
shader.inputs['Metallic'].default_value=.69
nodes=gold.node_tree.nodes
link=gold.node_tree.links.new
coord=nodes.new('ShaderNodeTexCoord')
grain=nodes.new('ShaderNodeTexNoise')
grain.inputs['Scale'].default_value=24
grain.inputs['Detail'].default_value=6
link(coord.outputs['Object'],grain.inputs[0])
patina=nodes.new('ShaderNodeValToRGB')
for e,p,c in zip(patina.color_ramp.elements,[.27,.68],[(.54,.195,.017,1),(1,.53,.075,1)]):
    e.position=p
    e.color=c
link(grain.outputs[0],patina.inputs[0])
link(patina.outputs[0],shader.inputs['Base Color'])
bump=nodes.new('ShaderNodeBump')
bump.inputs['Strength'].default_value=.22
bump.inputs['Distance'].default_value=.009
link(grain.outputs[0],bump.inputs['Height'])
link(bump.outputs[0],shader.inputs['Normal'])
link(grain.outputs[0],shader.inputs['Roughness'])

edge = tint(gold.copy(),'FFDA68')
bronze = tint(gold.copy(),'B76016')

def mount(o,parent,pos):
    s.collection.objects.link(o)
    o.parent=parent
    o.matrix_parent_inverse=parent.matrix_world.inverted()
    o.location=pos
    bpy.context.view_layer.update()
    return o

def loft(name,parent,points,radii,materials,aspect=1,axis=(.78,.63,0),bands=None,power=1):
    pts=list(map(V,points))
    verts,faces=[],[]
    def profile(x):
        return abs(x)**power * (1 if x>0 else -1)
    N=24
    for i,(p,r) in enumerate(zip(pts,radii)):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        v=t.cross(V(axis)).normalized()
        u=v.cross(t)
        for j in range(N):
            a=2*pi*j/N
            verts.append(p-pts[0]+r*(u*profile(cos(a))+v*aspect*profile(sin(a))))
            if i:
                k=(i-1)*N+j
                l=(i-1)*N+(j+1)%N
                faces.append((k,l,l+N,k+N))
    faces.extend([tuple(reversed(range(N))),tuple(range(len(verts)-N,len(verts)))])
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    for m in materials: data.materials.append(m)
    for f in data.polygons:
        f.use_smooth=True
        if bands: f.material_index=bands.get(f.index//N,0)
    obj=mount(O.new(name,data),parent,pts[0])
    obj.modifiers.new('Silk','SUBSURF').levels=2
    return obj

def leaf(parent,start,end,width,normal,mat):
    a,b=V(start),V(end)
    n=V(normal)
    axis=(b-a).cross(n)
    ts=[0,.16,.36,.6,.82,1]
    pts=[a.lerp(b,t)+n*width*.46*sin(pi*t) for t in ts]
    loft('Leaf mantle',parent,pts,[width*r for r in [.22,.73,1,.84,.44,.025]],[M[mat]],.38,axis)
    vein=[p+n*width*r for p,r in zip(pts,[.09,.26,.35,.29,.15,.01])]
    loft('Midrib',parent,vein,[.025,.065,.06,.05,.03,.005],[M['B4E600']],1,axis)

for d,side in [(-1,'Left'),(1,'Right')]:
    hand=O['Gauntlet'+side]
    for o in list(hand.children):
        if o.name.startswith(('Knuckle','Finger curl','Thumb')):
            bpy.data.objects.remove(o,do_unlink=True)
    # Each finger folds back into the palm under the load-bearing knuckle.
    for j in range(4):
        w=[.72,.76,.71,.61][j]
        x=5.42+j*1.14
        y=-7.51+[.14,0,.09,.39][j]
        z=[.78,.82,.78,.67][j]
        pts=[(d*(x+dx),y+dy,h) for dx,dy,h in [
             (.58,2.87,3.59),(.4,1.6,3.06),(.16,.36,2.67),(.06,.08,2.31),
             (0,0,1.7),(-.04,0,z+.22),(-.05,.18,z),(-.08,.72,z),(-.1,1.62,z+.18),(-.1,1.96,1.55)]]
        loft('Folded digit',hand,pts,[w*r for r in [.67,1,1.09,1.06,.91,.94,1,1,.85,.5]],
             [M['592771'],M['482052']],1.11,(1,0,0),{7:1,8:1},.58)
    loft('Opposed thumb',hand,[(d*x,y,z) for x,y,z in [(6,-4.7,2.68),(5,-5.28,2.12),
         (4.56,-5.95,1.74),(4.38,-6.39,1.42),(4.55,-6.7,1.12),(5.24,-6.73,1.01),(5.52,-6.7,1.2)]],
         [.71,.93,.81,.73,.67,.58,.24],[M['482052']],1,(0,0,1),power=.75)
    shoulder=O['Pauldron'+side]
    for i in range(5):
        a=i*.78-1.56
        x,y=d*cos(a),sin(a)
        leaf(shoulder,(d*5.25,-.25,12.45),(d*5.75+x*3.55,y*3.35-.25,9.15+abs(y)*.38),
             1.52,(x*.72,y*.72,.75),['6DA400','80B500','94C800','76AF00','6DA400'][i])
    for y in [-.65,.65]:
        leaf(shoulder,(d*5,-.15,12.45),(d*8.3,y*3,10.2),1.28,(d*.55,y*.5,1),'91C500')
    for i in range(3):
        y=i-1
        leaf(O['Rear'+side],(d*4.1,4.1,6.6),(d*7.5,4.6+y*2.4,3.45),1.05,(d*.7,y*.5,.8),'80B500')
    for o in shoulder.children:
        if o.name.startswith('Armor rivet'):
            o.location += shoulder.matrix_world.inverted().to_3x3() @ V((0,0,-.35))

# Interlocking shells on a continuous muscular core.
path=list(map(V,[(0,3,5),(-1,6.5,7),(-1.8,9,10),(-2,9.6,13.7),(-1.7,8.85,17.45),
                 (-1,6.1,20.35),(-.3,2,21.35),(.2,-1.9,21.0),(.55,-5.4,19.9)]))
tail=mount(O.new('Tail',None),O['Body'],path[0])
tail.empty_display_size=.5
loft('Tail spine',tail,path,[1.55,2,1.94,1.8,1.72,1.65,1.54,1.43,1.32],[M['412054']])
for i in range(1,len(path)-1):
    p=path[i]
    t=(path[i+1]-path[i-1]).normalized()
    r=2.56-i*.078
    loft('Solar band',tail,[p+t*u for u in [-1.46,-1.42,-1.31,-1.19,-1.04,-.97,-.88,-.78,.89,1.09,1.22,1.32,1.35]],
         [r*f for f in [.8,.96,1,1,.99,.95,.95,.99,.96,.94,.94,.9,.75]],[gold,edge,bronze],bands={0:2,1:1,2:1,4:2,5:2,6:2,9:1,10:1,11:2},power=.72)
loft('Venom barb',tail,[path[-2],path[-1],(.7,-7.4,18.95),(.85,-8.6,17.55),(.9,-8.6,16.3),(.95,-7.9,15.02)],
     [1.45,1.96,1.48,1.02,.49,.025],[gold])
loft('Counter hook',tail,[(.2,-2.45,20.7),(.25,-2.8,19),(.4,-3.8,17.85),(.45,-5.15,17.05),(.55,-6.1,16.86)],
     [1,1,.77,.46,.025],[gold])
for frame,angle in [(1,0),(10,0),(20,.055),(45,.035),(60,0)]:
    tail.rotation_euler.x=angle
    tail.keyframe_insert('rotation_euler',frame=frame)

O['Backdrop'].scale *= 3
s.camera.location=(-35,-30,14)
s.camera.rotation_euler=(V((0,0,11.1))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.camera.data.ortho_scale=27
s.render.resolution_x=s.render.resolution_y=1440
s.render.resolution_percentage=int(sys.argv[1]) if len(sys.argv)>1 else 100
s.cycles.samples=12 if s.render.resolution_percentage==100 else 4
bpy.context.preferences.filepaths.save_version=0
s.frame_set(1)
assert all(o.parent for o in O['VenomKong'].children_recursive)
assert len(O['Tail'].children)==10
s.render.filepath='//VenomPreview.png'
file=str(folder/'VenomKong.blend')
bpy.ops.wm.save_as_mainfile(filepath=file,compress=True)
bpy.ops.wm.open_mainfile(filepath=file)
s=bpy.context.scene
for f,label in [(20,'Chase'),(1,'Rest')]:
    s.frame_set(f)
    assert abs(bpy.data.objects['Jaw']['Open']-int(f==20))<.001
    s.render.filepath=str(folder/('Venom'+label+'.png'))
    bpy.ops.render.render(write_still=True)
