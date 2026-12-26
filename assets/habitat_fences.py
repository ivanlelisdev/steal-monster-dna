"""Run with standalone bpy 4.3. One unit per stud, Z up, frontage toward -Y."""
from pathlib import Path
from math import pi, sin, cos, radians, copysign
import bpy as b
from mathutils import Vector
import bmesh
import sys

assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
out=Path(__file__).resolve().parent
def color(h):
    return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def paint(name,h,metal=.15,rough=.31,glow=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    m.diffuse_color=p.inputs['Base Color'].default_value=color(h)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    if glow:
        p.inputs['Emission Color'].default_value=color(h)
        p.inputs['Emission Strength'].default_value=glow
    return m

white=paint('Porcelain','edf2ff',.28)
black=paint('Graphite','23213a',.37)
steel=paint('Gunmetal','484766',.55)
mint=paint('Mint diode','29ffab',0,.24,1.5)
teal=paint('Lagoon','12bbae',.42)
blue=paint('Cobalt','2257da',.43)
navy=paint('Marine','122c69')
silver=paint('Titanium','adbef4',.55)
cyan=paint('Ion','00b2f8',.12,.23,.55)
ice=paint('Hot filament','adffff',0,.2,2)
plum=paint('Aubergine','813773',.15,.42)
vine=paint('Tendril','107675',.19)
chart=paint('Bud','c7f630')
violet=paint('Amethyst','573682',.42)
purple=paint('Iris','9954ef',.35)
lilac=paint('Crystal heart','df93ff',.22,.22,.52)
pink=paint('Crystal edge','fbcaff',.1,.25,1.1)
charcoal=paint('Basalt','36303e',.48)
amber=paint('Ember','ff7104',.18,.28,1.65)
hot=paint('Solar core','ffda44',0,.2,2.4)
gold=paint('Sun gold','ffb725',.68,.26)
space=paint('Nebula','3021b3',.26,.21,.36)
star=paint('Starlight','d9faff',.05,.19,3)
indigo=paint('Ultraviolet','594aff',.22,.27,1.5)

def collection(name):
    c=b.data.collections.new(name)
    scene.collection.children.link(c)
    return c
def put(o,name,pos,mat=None,parent=None):
    o.name=name
    if o not in coll.objects.values(): coll.objects.link(o)
    for c in list(o.users_collection):
        if c!=coll:c.objects.unlink(o)
    if parent:o.parent=parent
    o.location=pos
    if mat:o.data.materials.append(mat)
    return o
def empty(name,pos,parent=None):
    o=put(b.data.objects.new(name,None),name,pos,parent=parent)
    o.empty_display_size=.28
    return o
def finish(o,name,pos,m,edge=0,smooth=True):
    put(o,name,pos,m,root)
    if smooth:
        for p in o.data.polygons:p.use_smooth=True
    if edge:
        mod=o.modifiers.new('Soft edge','BEVEL')
        mod.width=edge
        mod.segments=3
        mod.harden_normals=True
        o.modifiers.new('Panel normals','WEIGHTED_NORMAL')
    return o
def box(name,pos,size,m,edge=.07,rot=0):
    b.ops.mesh.primitive_cube_add(size=1)
    o=b.context.object
    for v in o.data.vertices:v.co=tuple(x*s for x,s in zip(v.co,size))
    o.rotation_euler.y=rot
    return finish(o,name,pos,m,edge)
def orb(name,pos,size,m):
    b.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=14)
    o=b.context.object
    for v in o.data.vertices:v.co=tuple(x*s for x,s in zip(v.co,size))
    return finish(o,name,pos,m)
def rod(name,a,z,r,m,edge=.035,n=32):
    d=Vector(z)-Vector(a)
    b.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d.length)
    o=b.context.object
    o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return finish(o,name,Vector(a)+d*.5,m,edge)
def mesh(name,vs,fs,m,edge=0,smooth=True):
    data=b.data.meshes.new(name)
    data.from_pydata(vs,[],fs)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),name
    bm.to_mesh(data)
    bm.free()
    data.update()
    return finish(b.data.objects.new(name,data),name,(0,0,0),m,edge,smooth)
def shell(name,rows,m,n=32,power=1,smooth=True,edge=0):
    vs=[];fs=[]
    for x,y,z,r,d in rows:
        for k in range(n):
            a=2*pi*k/n
            vs.append((x+r*copysign(abs(cos(a))**power,cos(a)),y+d*copysign(abs(sin(a))**power,sin(a)),z))
    for i in range(len(rows)-1):
        for k in range(n):
            j=i*n+k; l=i*n+(k+1)%n
            fs.append((j,l,l+n,j+n))
    fs.extend([tuple(reversed(range(n))),tuple(range(len(vs)-n,len(vs)))])
    return mesh(name,vs,fs,m,edge,smooth)
def body(name,profile,m,**kw):
    return shell(name,[(0,0,z,r,r*.88) for z,r in profile],m,**kw)
def curve(name,points,r,m):
    data=b.data.curves.new(name,'CURVE')
    data.dimensions='3D';data.bevel_depth=r;data.bevel_resolution=3
    data.resolution_u=10;data.use_fill_caps=True
    path=data.splines.new('BEZIER');path.bezier_points.add(len(points)-1)
    for v,p in zip(path.bezier_points,points):
        v.co=p[:3];v.radius=p[3] if len(p)>3 else 1
        v.handle_left_type=v.handle_right_type='AUTO'
    return put(b.data.objects.new(name,data),name,(0,0,0),m,root)
def prism(name,xz,front,back,m,edge):
    n=len(xz)
    return mesh(name,[(x,y,z) for y in (front,back) for x,z in xz],
        [tuple(range(n)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m,edge)
def ring(name,pos,r,t,m):
    b.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=t,major_segments=48,minor_segments=10)
    return finish(b.context.object,name,pos,m)
def glint(x,y,z,r):
    prism('Flare',[(x+cos(i*pi/4)*r*(.35 if i%2 else 1),z+sin(i*pi/4)*r*(.35 if i%2 else 1)) for i in range(8)],y-.04,y+.04,star,.013)

def post(t):
    if t==0:
        body('Foot',[(0,1.15),(.12,1.17),(.34,1.08),(.43,.93)],black,edge=.04)
        body('Enamel casing',[(.26,.94),(.45,1),(2.88,1),(3.25,.94),(3.45,.79)],white,power=.62,edge=.09)
        body('Cap',[(3.38,.78),(3.64,.72),(3.78,.56)],steel,edge=.07)
        for s in (-1,1):
            rod('Bezel',(0,s*.79,2.42),(0,s*1.01,2.42),.46,steel)
            orb('Sensor',(0,s*1.01,2.42),(.305,.14,.305),mint)
            box('Heel',(0,s*.86,.78),(.6,.19,1.06),steel,.09)
    if t==1:
        body('Boot',[(0,1.13),(.17,1.13),(.62,.88)],silver,power=.43,edge=.07)
        body('Battery housing',[(.48,.91),(.72,.83),(2.75,.84),(3.17,1),(3.52,.94),(4,.58)],blue,power=.46,edge=.095)
        for s in (-1,1):
            box('Socket',(0,s*.73,1.97),(.91,.35,2.16),navy,.17)
            box('Charge cell',(0,s*.91,1.97),(.51,.19,1.74),cyan,.094)
            prism('Cap plate',[(-.49,3.92),(.49,3.92),(.22,3.47),(-.22,3.47)],s*.57,s*.91,silver,.055)
    if t==2:
        body('Pod',[(0,.86),(.16,1),(.6,1.03),(1.5,.76),(2,.82),(2.55,1.03),(2.98,.99),(3.37,.71),(3.61,.28)],plum,edge=.09)
        for s in (-1,1):
            curve('Sprout',[(s*.23,0,3.18,1.3),(s*.39,0,3.69,.86),(s*.7,0,3.99,.52),(s*.97,0,4.06,.08)],.39,plum)
            for k in (-1,1):
                curve('Sepal',[(k*.42,s*.42,.11,.83),(k*.5,s*.56,.73,1),(k*.54,s*.46,1.46,.59),(k*.84,s*.31,2.26,.04)],.37,vine)
            orb('Bud rim',(0,s*.81,2.68),(.49,.2,.49),vine)
            orb('Seed',(0,s*.97,2.68),(.32,.17,.32),mint)
            orb('Seedlet',(0,s*.73,1.97),(.105,.11,.105),chart)
    if t==3:
        box('Foot',(0,0,.2),(2.25,1.92,.4),violet,.12)
        body('Cradle',[(.27,1),(.66,.91),(1.32,.64),(1.64,.82)],violet,power=.48,edge=.08)
        gem=body('Quartz',[(1.27,.52),(2.82,.89),(3.52,.82),(4.43,.035)],lilac,n=6,smooth=False,edge=.026)
        gem.data.materials.append(purple);gem.data.materials.append(pink)
        for face in gem.data.polygons:face.material_index=[0,1,0,1,0,2][face.index%6]
        for s in (-1,1):
            prism('Crystal fork',[(s*x,z) for x,z in [(.27,1.17),(.87,1.4),(1.19,2.48),(1.02,2.76),(.51,1.73)]],-.72,.72,violet,.074)
            box('Cell',(0,s*.77,.79),(.73,.18,.42),lilac,.08)
    if t==4:
        body('Greave',[(0,1.14),(.23,1.1),(.97,.8),(1.68,.92),(2.23,1.12),(2.82,.78),(3,.45)],charcoal,power=.6,edge=.08)
        shell('Raptor spur',[(x,0,z,r,r*.91) for x,z,r in [(-.21,2.56,.69),(-.17,3.05,.72),(.04,3.48,.59),(.42,3.87,.47),(.92,4.21,.29),(1.45,4.39,.025)]],steel,edge=.05)
        for s in (-1,1):
            for r,y,m in [(.95,.78,black),(.66,.97,amber),(.35,1.07,hot)]:
                prism('Magma inlay',[(0,2-r),(.68*r,2),(0,2+r),(-.68*r,2)],s*(y-.18),s*(y+.12),m,.07)
    if t==5:
        body('Gold plinth',[(0,1.16),(.16,1.17),(.44,.95)],gold,edge=.065)
        body('Socket',[(.36,.84),(.68,.82),(1.08,.71)],white,edge=.08)
        for s in (-1,1):
            shell('Orbit fork',[(s*x,0,z,r,d) for x,z,r,d in [(.36,.56,.41,.62),(.48,1.14,.4,.59),(.92,1.8,.42,.54),(1.14,2.45,.36,.47),(1.13,2.98,.32,.39),(.94,3.53,.26,.34),(.63,4,.18,.23),(.31,4.36,.025,.04)]],white,edge=.045)
            curve('Filigree',[(s*.22,-.56,.61),(s*.46,-.55,1.36),(s*.92,-.44,2.23),(s*.93,-.32,3.2),(s*.49,-.15,4.09,.27)],.077,gold)
        orb('Gravity well',(0,0,2.5),(.92,.92,.92),space)
        ring('Equator',(0,0,2.5),1.52,.104,gold)
        for s in (-1,1):
            glint(0,s*.92,2.64,.53)
            for x,z in [(.48,.32),(-.42,-.41),(-.38,.48),(.58,-.21)]:
                orb('Stardust',(x,s*.72,z+2.5),(.055,)*3,star)

def span(t):
    for z in (1.17,2.75):
        if t<2:
            for s in (-1,1):
                rod('Coupler',(s*2.75,0,z),(s*3.36,0,z),.37,black,.07)
            rod('Conduit',(-2.93,0,z),(2.93,0,z),.19,teal if t==0 else cyan)
            if t==1:rod('Filament',(-2.93,-.165,z),(2.93,-.165,z),.047,ice)
        elif t==2:
            dip=.5 if z>2 else .22
            curve('Tendril',[(-3.38,0,z,1.27),(0,0,z-dip,1),(3.38,0,z,1.27)],.19,vine)
            rod('Bud joint',(-.21,0,z-dip),(.21,0,z-dip),.254,chart,.06)
        elif t==3:
            box('Crystal band',(0,0,z),(6.92,.34,.35),purple,.08)
            for s in (-1,1):box('Refraction',(0,.17*s,z),(6.78,.05,.119),pink,.02)
        elif t==4:
            for w,d,m in [(.26,.28,charcoal),(.047,.297,amber)]:
                path=[(-3.34,z),(-2.31,z),(-1.87,z-.18),(1.87,z-.18),(2.31,z),(3.34,z)]
                prism('Hot seam' if m==amber else 'Armor',[(x,h+w) for x,h in path]+[(x,h-w) for x,h in reversed(path)],-d,d,m,w*.45)
        else:
            rod('Beam',(-3.53,0,z),(3.53,0,z),.145,space)
            rod('Energy line',(-3.53,-.122,z),(3.53,-.122,z),.042,indigo)
            for x in ([-1.52,1.52] if z>2 else [-2.1,0,2.1]):glint(x,-.1,z,.232)
def copy_group(source,name,pos):
    e=empty(name,pos,group)
    for obj in source.children:
        dup=obj.copy()
        coll.objects.link(dup)
        dup.parent=e
    return e

coll=collection('Studio')
studio=coll
grass=paint('Meadow','9adb28',0,.54)
ground=paint('Ivory','f2f5ff',0,.86)
ink=paint('Ink','121843',0,.8)
font=b.data.fonts.load('C:/Windows/Fonts/ARLRDBD.TTF')
angle=radians(16)
def label(text,x,y,z,width):
    data=b.data.curves.new(text,'FONT')
    data.body=text;data.font=font;data.align_x='CENTER';data.align_y='CENTER'
    ob=put(b.data.objects.new(text,data),text,(x,y,z),ink)
    ob.rotation_euler.x=pi/2-angle
    b.context.view_layer.update()
    ob.scale*=width/ob.dimensions.x
    ob.visible_shadow=False

names=['Scout','Pulse','Spore','Prism','Apex','Nova']
for t,name in enumerate(names):
    x=(-10 if t%2==0 else 10)
    y=(1-t//2)*27
    coll=collection('%02d  %s'%(t+3,name))
    group=empty(name,(x,y,0))
    group['slots']=t+3
    group['pitch']=8
    root=empty('Post '+name,(0,0,0),group)
    post(t)
    copy_group(root,'West '+name,(-8,0,0))
    copy_group(root,'East '+name,(8,0,0))
    root=empty('Span '+name,(-4,0,0),group)
    span(t)
    copy_group(root,'Return '+name,(4,0,0))
    # Optional linked layout proof: L corner, two terminal posts and a clear gate.
    sample=collection('Fit check - '+name)
    sample.hide_render=True
    sample.hide_viewport=True
    coll=sample
    group=empty('Corner and gate '+name,(x-4,y-8,0))
    for px,py in [(0,8),(16,8),(24,8),(0,16)]:
        copy_group(b.data.objects['Post '+name],
                   'Terminal '+name,(px,py,0))
    copy_group(root,'Gate rail '+name,(20,8,0))
    copy_group(root,'Corner rail '+name,(0,12,0)).rotation_euler.z=pi/2
    coll=studio
    root=empty('Display '+name,(x,y,0))
    box('Grass',(0,0,-.195),(19.08,3.02,.39),grass,.16)
    for j in range(-9,10):
        if abs(j) in (0,1,7,8,9):continue
        for d in (-1,0,1):rod('Stud',(j,d,-.04),(j,d,.12),.246,grass,.034,16)
    label(str(t+3)+' Slots  /  '+name,x,y-6.6,.08,8.3)
root=None
box('Sweep',(0,0,-.65),(180,200,.5),ground)
label('MUTOPIA   /   HABITAT FENCES',0,27,6.02,22)
# Keep the finished lettering portable without bundling a system font.
b.ops.object.select_all(action='DESELECT')
for title in studio.objects:
    if title.type=='FONT':
        title.select_set(True)
        b.context.view_layer.objects.active=title
b.ops.object.convert(target='MESH')
b.data.fonts.remove(font)
def aim(ob,target):
    ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
b.ops.object.camera_add(location=(0,-94*cos(angle),94*sin(angle)+2))
cam=b.context.object
scene.camera=cam
cam.data.type='ORTHO'
cam.data.ortho_scale=40.6
aim(cam,(0,0,2))
for y in (-27,0,27):
    for x,dy,z,en,size in [(-12,-9,17,3400,11),(14,-8,11,1450,10),(0,8,14,3000,10)]:
        b.ops.object.light_add(type='AREA',location=(x,y+dy,z))
        lamp=b.context.object
        lamp.data.energy=en
        lamp.data.shape='DISK'
        lamp.data.size=size
        aim(lamp,(0,y,1))
scene.world=b.data.worlds.new('Softbox')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.49,.53,.67,1)
scene.render.engine='CYCLES'
scene.cycles.samples=12
scene.cycles.use_denoising=True
scene.cycles.max_bounces=4
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - High Contrast'
scene.render.resolution_x=2400
scene.render.resolution_y=1500
scene.render.resolution_percentage=100
scene.render.filepath='//HabitatFences.png'
b.ops.object.select_all(action='DESELECT')
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.color_type='MATERIAL'
b.ops.wm.save_as_mainfile(filepath=str(out/'HabitatFences.blend'),compress=True)
b.ops.wm.open_mainfile(filepath=str(out/'HabitatFences.blend'))
for name in names:
    group=b.data.objects[name]
    assert len(group.children)==5
    assert sorted(o.location.x for o in group.children)==[-8,-4,0,4,8]
    assert all(o.children for o in group.children)
    sample=b.data.objects['Corner and gate '+name]
    assert len(sample.children)==6
    for rail in [o for o in sample.children if 'rail' in o.name]:
        for dx in (-4,4):
            p=rail.location + rail.rotation_euler.to_matrix() @ Vector((dx,0,0))
            assert any((o.location-p).length<.001 for o in sample.children if 'Terminal' in o.name)
scene=b.context.scene
if '--proof' in sys.argv:
    scene.render.resolution_percentage=50
    scene.render.filepath=str(out/'proof.png')
    scene.cycles.samples=4
b.ops.render.render(write_still=True)

