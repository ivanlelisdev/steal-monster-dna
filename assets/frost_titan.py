"""Frost Titan studio master. Run in a separate bpy 4.3 process."""
import bpy as b, math, sys
from math import sin,cos,pi,radians
from mathutils import Vector,Quaternion
from pathlib import Path
out=Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
def empty(name,p,parent=None):
    o=b.data.objects.new(name,None)
    s.collection.objects.link(o)
    o.parent=parent
    o.location=Vector(p)-(parent.matrix_world.translation if parent else Vector())
    o.empty_display_size=.18
    b.context.view_layer.update()
    return o
root=empty('Frost Titan',(0,0,0))
root['species']=33
def material(name,h,metal=0,rough=.67):
    m=b.data.materials.new(name)
    m.use_nodes=True
    t=m.node_tree
    sh=t.nodes.get('Principled BSDF')
    c=[(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]
    m.diffuse_color=(*c,1)
    sh.inputs['Base Color'].default_value=(*c,1)
    sh.inputs['Roughness'].default_value=rough
    sh.inputs['Metallic'].default_value=metal
    if name=='Eye':
        sh.inputs['Emission Color'].default_value=(*c,1)
        sh.inputs['Emission Strength'].default_value=3
    if name in ('Eye','Ivory','Obsidian','Floor'):return m
    def node(kind,x,y):
        o=t.nodes.new('ShaderNode'+kind);o.location=(x,y);return o
    link=t.links.new
    tc=node('TexCoord',-1000,0)
    source=tc.outputs['Object']
    if name.startswith('Fur'):
        sh.inputs['Sheen Weight'].default_value=.31
        comb=node('VectorMath',-900,-250)
        comb.operation='MULTIPLY'
        comb.inputs[1].default_value=(8,6,.48)
        link(source,comb.inputs[0])
        source=comb.outputs[0]
    for k,freq in enumerate((3.8,58)):
        n=node('TexNoise',-780,300-k*380)
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=4
        link(source,n.inputs['Vector'])
        if k==0:
            r=node('ValToRGB',-490,320)
            for e,f,p in zip(r.color_ramp.elements,(.73,1.18),(.24,.76)):
                e.color=(*[v*f for v in c],1);e.position=p
            link(n.outputs[0],r.inputs[0])
            link(r.outputs[0],sh.inputs['Base Color'])
        else:
            bump=node('Bump',-310,-100)
            bump.inputs['Strength'].default_value=.27
            bump.inputs['Distance'].default_value=.022
            link(n.outputs[0],bump.inputs['Height'])
            link(bump.outputs[0],sh.inputs['Normal'])
    return m
def finish(o,n,p,m,bevel=0,q=None):
    o.name=n
    o.parent=joint
    o.location=Vector(p)-joint.matrix_world.translation
    if q:o.rotation_mode='QUATERNION';o.rotation_quaternion=q
    o.data.materials.append(m)
    if bevel:
        mod=o.modifiers.new('Rounded edge','BEVEL')
        mod.width=bevel;mod.segments=5;mod.limit_method='ANGLE';mod.angle_limit=.36
        mod.harden_normals=True
        o.modifiers.new('Face weighting','WEIGHTED_NORMAL')
    for f in o.data.polygons:f.use_smooth=True
    return o
def mesh(n,p,v,f,m,r,q=None):
    d=b.data.meshes.new(n)
    d.from_pydata(v,[],f);d.update()
    o=b.data.objects.new(n,d);s.collection.objects.link(o)
    return finish(o,n,p,m,r,q)
def rot(a):return Quaternion((0,1,0),radians(a))
def slab(n,p,outline,d,m,r=.06,a=0):
    N=len(outline)
    if sum(x*outline[(i+1)%N][1]-z*outline[(i+1)%N][0] for i,(x,z) in enumerate(outline))<0:outline=outline[::-1]
    v=[(x,y,z) for y in (-d/2,d/2) for x,z in outline]
    f=[list(range(N)),list(reversed(range(N,2*N)))]
    for i in range(N):
        j=(i+1)%N;f.append((j,i,i+N,j+N))
    return mesh(n,p,v,f,m,r,rot(a))
def box(n,p,size,m,r=.07,a=0):
    x,d,z=size;x/=2;z/=2
    return slab(n,p,[(-x,-z),(x,-z),(x,z),(-x,z)],d,m,r,a)
def ball(n,p,size,m):
    b.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24)
    o=b.context.object
    for v in o.data.vertices:
        for i in range(3):v.co[i]*=size[i]
    return finish(o,n,p,m)
def shell(n,p,w,d,h,m,r=.09,q=None,taper=.88):
    v=[];N=12
    for z,scale in [(-.5,taper),(-.24,1),(.27,.99),(.5,taper)]:
        for i in range(N):
            a=(i+.5)*2*pi/N
            def curve(x):return math.copysign(abs(x)**.62,x)
            v.append((w*.5*scale*curve(cos(a)),d*.5*scale*curve(sin(a)),z*h))
    f=[list(reversed(range(N))),list(range(3*N,4*N))]
    for j in range(3):
        for i in range(N):
            a=j*N+i;c=j*N+(i+1)%N;f.append((a,c,c+N,a+N))
    return mesh(n,p,v,f,m,r,q)
def bone(n,a,c,w,d,m,r=.11):
    a,c=Vector(a),Vector(c)
    return shell(n,(a+c)/2,w,d,(c-a).length,m,r,(c-a).to_track_quat('Z','Y'))
white=material('Fur • snow','F4F6FF')
bluewhite=material('Fur • shadow','B3C8EB')
pearl=material('Fur • pearl','DFE7FF')
blue=material('Tundra hide','32669F')
deep=material('Glacier blue','174477')
azure=material('Cobalt','227ED0',.13,.43)
ice=material('Rime','26CFFF',.22,.29)
rim=material('Silver frost','94EFFF',.21,.29)
glint=material('Eye','00D7FF')
dark=material('Obsidian','101326')
lip=material('Gums','4F1F36')
red=material('Tongue','DE4961')
ivory=material('Ivory','FFF8DE')
floor=material('Floor','F4F7FF')

# Tapered strands with a central ridge, curved in the local growth direction.
def tuft(a,c,w,m=white,bend=.18,thick=.54):
    a,c=Vector(a),Vector(c)
    q=(c-a).to_track_quat('Z','Y')
    # Orient the ridge toward the outside even for almost horizontal locks.
    from mathutils import Matrix
    z=(c-a).normalized()
    y=Vector((0,1,0))
    x=y.cross(z).normalized()
    q=Matrix((x,z.cross(x),z)).transposed().to_quaternion()
    v=[];f=[]
    profile=[(-1,0),(-.69,-.61),(-.17,-.95),(0,-1.22),(.18,-.91),(.69,-.56),(1,0),(.5,.79),(0,1),(-.5,.79)]
    N=len(profile)
    steps=[(0,.29),(.12,.8),(.33,1),(.58,.84),(.81,.45),(.96,.13),(1,.016)]
    for t,r in steps:
        for u,h in profile:
            v.append((u*w*r/2,h*w*r*thick/2-bend*sin(pi*t),t*(c-a).length))
    f.append(list(reversed(range(N))))
    for j in range(len(steps)-1):
        for i in range(N):
            u=j*N+i;k=j*N+(i+1)%N
            f.append((u,k,k+N,u+N))
    f.append(list(range(len(v)-N,len(v))))
    o=mesh('Frost lock',a,v,f,m,0,q)
    mod=o.modifiers.new('Groom smoothing','SUBSURF')
    mod.levels=2;mod.render_levels=2

def crystal(p,r,h,angle):
    v=[];f=[];N=6
    for z,w in [(0,.75),(.16,1),(.68,.9),(1,.035)]:
        for i in range(N):
            a=i*pi/3+.2
            v.append((r*w*cos(a),r*w*sin(a),h*z))
    for j in range(3):
        for i in range(N):
            u=j*N+i;k=j*N+(i+1)%N
            f.append((u,k,k+N,u+N))
    f.extend([list(reversed(range(N))),list(range(18,24))])
    o=mesh('Ice spire',p,v,f,ice,.027,rot(angle))
    o.data.materials.append(azure);o.data.materials.append(rim)
    for i,poly in enumerate(o.data.polygons):
        poly.material_index=2 if i in (12,14,16) else 1 if i in (1,3,5,7,9) else 0

joint=empty('Body',(0,0,3.3),root)
ball('Chest',(0,.04,3.82),(2.38,1.51,1.89),blue)
ball('Hips',(0,.26,2.61),(1.65,1.22,1.12),deep)
ball('Neck',(0,-.36,4.92),(1.66,1.21,1.22),bluewhite)
for k in (-1,1):
    for i in range(3):
        x=.28+i*.53
        tuft((k*x,-.83,3.95+i*.16),(k*(x+.16),-1.04,2.05+i*.24),1.07,blue if i else azure,.28)
        tuft((k*x,-1,4.61),(k*(x+.43),-1.26,2.78+i*.32),1.05,bluewhite,.29)
        tuft((k*x,-1.11,4.93),(k*(x+.34),-1.43,3.34+i*.24),.94,pearl,.26)
tuft((0,-1.18,4.6),(0,-1.51,2.6),1.17,pearl,.22)
joint=empty('Back',(0,.67,4.48),root)
ball('Mantle',(0,.53,4.49),(2.16,1.27,1.62),bluewhite)
for i in range(-3,4):
    x=i*.53
    tuft((x,1,5.64-.07*i*i),(x*1.23,1.47,2.49+.085*i*i),1.22,pearl,-.46)
    tuft((x,.07,5.53-.065*i*i),(x*1.24,1.76,4.12-.06*i*i),1.14,white,-.23)

for k,label in [(-1,'Left'),(1,'Right')]:
    joint=empty('Rear'+label,(k*.82,.32,2.34),root)
    bone('Thigh',(k*.78,.19,2.58),(k*1.71,.32,1.35),1.42,1.51,blue,.22)
    ball('Shin',(k*1.71,.4,1.08),(.77,.72,.92),bluewhite)
    ball('Sole',(k*1.79,.18,.33),(.89,.87,.33),deep)
    for i in range(-1,2):
        shell('Toe',(k*1.81+i*.51,-.38,.301),.61,.98,.602,azure,.12)
        x=k*1.69+.38*i
        tuft((x,.02,2.02),(x+.33*i,-.17,.45+.13*abs(i)),.87,pearl if i else white,.31)
    joint=empty('Arm'+label,(k*2,0,4.56),root)
    elbow=Vector((k*3.24,-.41,3.08))
    wrist=Vector((k*3.48,-1.52,1.47))
    bone('Biceps',(k*1.84,.05,4.9),elbow,1.73,1.78,blue,.24)
    ball('Shoulder',(k*2.41,-.12,4.46),(1.14,1.17,.98),bluewhite)
    ball('Elbow',elbow,(1,1,1),blue)
    bone('Forearm',elbow+Vector((0,0,.46)),wrist,1.99,1.92,bluewhite,.21)
    # The fist is rolled onto its outside edge, with the fingers folding inwards.
    start=set(joint.children)
    shell('Palm',(0,.14,.26),1.84,1.17,1.43,blue,.23)
    shell('Wrist',(k*.46,.21,.71),1.48,1.19,1.09,blue,.21)
    for i,(x,w,length) in enumerate([(-.784,.598,1.02),(-.207,.633,1.12),(.367,.558,1.04),(.827,.496,.77)]):
        # Broad proximal phalanx, distinct bend, then a shorter tucked segment.
        y=.11*abs(i-1)
        shell('Proximal knuckle',(k*x,-.526+y,.177),w,1.02,length+.28,azure,.145,rot(-k*4))
        shell('Folded digit',(k*x,-.293+y,-length*.446),w*.975,1.153,.62,azure,.141,Quaternion((1,0,0),radians(-13)))
        shell('Fingertip',(k*x,.232+y,-length*.354),w*.85,.62,.55,blue,.15)
    bone('Thenar',(k*(-.64),.24,.76),(k*(-1.09),-.31,-.13),.717,.89,blue,.167)
    bone('Opposed thumb',(-k*1.026,-.313,-.183),(-k*.504,-.966,-.406),.58,.63,azure,.21)
    # Rotate about the palm center, then seat the outer knuckles on the ground.
    roll=Quaternion((0,0,1),radians(-k*7))@rot(k*38)
    hand=set(joint.children)-start
    for digit in hand:
        digit.location=roll@(digit.location+joint.matrix_world.translation)+Vector((k*3.59,-1.914,0))-joint.matrix_world.translation
        digit.rotation_mode='QUATERNION'
        digit.rotation_quaternion=roll@digit.rotation_quaternion
    b.context.view_layer.update()
    graph=b.context.evaluated_depsgraph_get()
    base=min((o.matrix_world@v.co).z for o in hand for v in o.evaluated_get(graph).data.vertices)
    for digit in hand:
        digit.location.z-=base+.19
    b.context.view_layer.update()
    for digit in hand:
        inverse=digit.matrix_world.inverted()
        for v in digit.data.vertices:
            point=digit.matrix_world@v.co
            if point.z<.1:
                point.z=max(0,point.z)**2/.1
                v.co=inverse@point
    b.context.view_layer.update()
    low=min((o.matrix_world@v.co).z for o in hand for v in o.evaluated_get(graph).data.vertices)
    for digit in hand: digit.location.z-=low
    for i in (-1,0,1):
        tuft((k*(3.11+i*.39),-1.46,3.12),(k*(3.82+i*.62),-2.09,1.48-i*.39),.82,pearl if i else white,.43)
    for i in range(-2,3):
        x=k*(3.25+i*.332)
        tuft((x,-.91+.16*abs(i),3.71),(x+k*(.28+i*.18),-1.72+.2*abs(i),1.15-.25*i),.96,pearl if i%2 else bluewhite,.32)
        tuft((x,-1.26+.12*abs(i),3.54),(x+k*(.53+.16*i),-2+.2*abs(i),1.76-.2*i),.85,white if i%2 else pearl,.28)
    for i in (-1,0,1):
        tuft((k*(3.44+.28*i),-.15,3.59),(k*(4.1+.27*i),-.36,1.45+.18*i),.95,pearl,.23)
    tuft((k*2.42,-.68,4.57),(k*2.07,-1.39,3.24),1.04,pearl,.24)
    tuft((k*2.58,-.79,4.54),(k*2.83,-1.57,3.04),1.09,white,.28)
    for x,y,z,r,h,a in [(2.44,.2,4.99,.59,2.16,9),(3.06,.17,4.6,.43,1.6,30),(3.4,.03,4.13,.34,1.22,54),(2.04,.44,5,.38,1.22,-12)]:
        crystal((k*x,y,z),r,h,k*a)
    shell('Glacial guard',(k*2.56,-.21,4.81),2.48,2.6,1.07,ice,.12,rot(k*23))
    shell('Guard trim',(k*2.63,-.21,4.53),2.61,2.66,.155,azure,.046,rot(k*23))
    box('Frost stud',(k*2.32,-1.52,4.98),(.58,.2,.5),rim,.088,k*17)
joint=head=empty('Head',(0,-.83,5.11),root)
ball('Skull',(0,-1.24,5.42),(1.26,1.01,1.16),pearl)
for k in (-1,1):
    def mirror(v):return [(k*x,z) for x,z in v]
    for i in range(4):
        tuft((k*.49,-1.17,6.29-i*.33),(k*(1.93-i*.09),-.36,6.22-i*.67),.86,bluewhite if i%2 else pearl,.28)
    tuft((k*.54,-1.63,6.07),(k*1.74,-1.21,5.53),.72,white,.25)
    tuft((k*.31,-1.58,6.02),(k*1.48,-.48,6.86),.58,pearl,.24)
    tuft((k*.16,-1.87,6.02),(k*.61,-.91,7.08),.54,white,.22)
    slab('Socket',(0,-2.125,5.77),mirror([(.046,.03),(.94,.43),(.79,-.19),(.34,-.26),(.09,-.15)]),.31,dark,.08)
    ball('Iris',(k*.44,-2.281,5.808),(.181,.071,.165),glint)
    ball('Pupil',(k*.4,-2.343,5.819),(.083,.038,.11),deep)
    ball('Glint',(k*.355,-2.378,5.866),(.038,.028,.041),ivory)
    tuft((k*.017,-2.33,5.76),(k*1.23,-1.91,6.35),.432,azure,.148)
    tuft((k*.012,-2.443,5.819),(k*1.18,-1.97,6.52),.422,white,.126)
    tuft((k*.65,-1.98,5.58),(k*1.66,-1.68,4.23),.84,pearl,.33)
    tuft((k*.64,-2.02,5.51),(k*1.18,-2.05,3.73),.86,white,.32)
    tuft((k*.45,-2.14,5.48),(k*1.33,-2.13,4.8),.53,white,.32)
box('Throat',(0,-2,4.987),(1.22,.61,1.02),dark,.22)
slab('Upper muzzle',(0,-2.278,5.36),[(-.75,-.34),(-.53,.19),(0,.27),(.53,.19),(.75,-.34),(0,-.145)],.43,pearl,.086)
slab('Nose',(0,-2.49,5.538),[(-.39,.066),(0,.128),(.39,.066),(.18,-.145),(-.18,-.145)],.257,deep,.066)
for k in (-1,1):
    ball('Nostril',(k*.183,-2.61,5.525),(.087,.021,.04),dark)
    slab('Upper fang',(k*.375,-2.34,5.134),[(-.106,.11),(.106,.11),(0,-.187)],.14,ivory,.028)
joint=jaw=empty('Jaw',(0,-1.45,5.11),head)
slab('Lower muzzle',(0,-2.2,4.939),[(-.73,.045),(0,.22),(.73,.045),(.54,-.35),(-.54,-.35)],.59,bluewhite,.108)
box('Lower gum',(0,-2.036,5.046),(1.1,.54,.158),lip,.07)
tongue=ball('Tongue',(0,-2.271,5.043),(.367,.194,.091),red)
for frame,reach in [(1,0),(10,0),(18,.184),(45,.184),(56,0)]:
    tongue.location.y=-2.12+1.45-1.5*reach
    tongue.keyframe_insert(data_path='location',index=1,frame=frame)
for k in (-1,1):
    bone('Mandible',(k*.571,-1.46,5.11),(k*.59,-2.155,4.839),.37,.38,bluewhite,.08)
    tuft((k*.37,-2.09,4.942),(k*.73,-1.94,3.477),.716,pearl,.313)
    tuft((k*.28,-2.32,4.91),(k*.557,-2.432,3.644),.523,white,.156)
tuft((0,-2.26,4.96),(0,-2.28,3.11),.94,pearl,.444)
tuft((0,-2.526,4.936),(0,-2.54,3.647),.644,white,.24)
s.render.fps=30
s.frame_end=60
for frame,angle in [(1,0),(10,0),(18,35),(23,31),(39,34),(45,34),(56,0)]:
    jaw.rotation_euler.x=radians(angle)
    jaw.keyframe_insert(data_path='rotation_euler',index=0,frame=frame)
for frame,name in [(1,'Rest'),(10,'Chase begins'),(18,'Roar'),(45,'Recover')]:
    s.timeline_markers.new(name,frame=frame)
root.scale=(3,3,3)
s.frame_set(1)
b.ops.mesh.primitive_plane_add(size=600,location=(0,0,-.001))
b.context.object.data.materials.append(floor)
b.context.object.name='Studio floor'
b.context.object.scale=(3,3,3)
s.world=b.data.worlds.new('Daylight')
s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.79,.84,1,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.44
def aim(o,p):
    o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for p,energy,size,color in [((-18,-24,36),12300,19,(1,.97,.97)),((20,-14,23),6850,16,(.82,.91,1)),((4,10,30),15900,15,(.53,.86,1))]:
    b.ops.object.light_add(type='AREA',location=p)
    o=b.context.object;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,10))
b.ops.object.camera_add(location=(-34,-60,13))
s.camera=b.context.object
aim(s.camera,(0,0,10.55))
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=33.7
s.camera.data.clip_end=1200
s.render.engine='CYCLES'
s.cycles.samples=3 if len(sys.argv)>1 else 8
s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=1152
s.render.resolution_percentage=int(sys.argv[1]) if len(sys.argv)>1 else 100
s.view_settings.look='AgX - Medium High Contrast'
b.ops.object.select_all(action='DESELECT')
jaw.select_set(True);b.context.view_layer.objects.active=jaw
b.context.preferences.filepaths.save_version=0
s.render.filepath='//FrostPreview.png'
b.ops.wm.save_as_mainfile(filepath=str(out/'FrostTitan.blend'),compress=True)
for f,name in [(1,'Rest'),(18,'Chase')]:
    s.frame_set(f)
    s.render.filepath=str(out/('Frost'+name+'.png'))
    b.ops.render.render(write_still=True)
