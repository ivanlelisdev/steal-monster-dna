"""Sand Colossus studio master. Run in a separate bpy 4.3 process."""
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
root=empty('Sand Colossus',(0,0,0))
root['species']=32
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
    for k,freq in enumerate((3.8,58)):
        n=node('TexNoise',-780,300-k*380)
        n.inputs['Scale'].default_value=freq
        n.inputs['Detail'].default_value=4
        link(tc.outputs['Object'],n.inputs['Vector'])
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
sand=material('Dune sandstone','C07B34')
light=material('Honey limestone','EFA440')
cream=material('Champagne','FFD989')
dark=material('Weathered umber','92502D')
brown=material('Ochre','945229')
gold=material('Sun gold','FFAF25',.53,.34)
sun=material('Electrum','FFDD56',.36,.37)
jade=material('Turquoise','129C9C',.15,.44)
deep=material('Blue patina','1C666B')
black=material('Obsidian','211426')
eye=material('Eye','30EBFF')
ivory=material('Ivory','FFEFCD')
red=material('Tongue','B63829')
floor=material('Floor','F1F5FF')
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
def drum(n,p,r,d,m):
    b.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=d)
    return finish(b.context.object,n,p,m,min(.055,d*.25),Quaternion((1,0,0),pi/2))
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
joint=empty('Back',(0,.85,5.38),root)
for radius,y,depth,mat in [(2.04,1.08,.48,brown),(2.01,.82,.17,gold),(1.83,.71,.12,dark),(1.74,.64,.12,sand),(1,.4,.25,gold),(.81,.24,.15,sun)]:
    drum('Solar disk',(0,y,5.38),radius,depth,mat)
for i in range(16):
    a=i*pi/8
    slab('Sun ray',(0,.49,5.38),[(-.24,1),(0,1.79),(.24,1),(0,.88)],.23,sun if i%2==0 else gold,.045,i*22.5)
for a in [-76,-56,56,76]:
    slab('Outer corona',(0,1,5.38),[(-.14,2),(-.28,2.71),(.28,2.71),(.14,2)],.42,light,.068,a)
joint=empty('Body',(0,0,3.35),root)
shell('Pelvis',(0,.14,2.19),2.07,1.48,1.17,dark,.18)
shell('Core',(0,0,3.16),1.91,1.62,2.08,brown,.16)
shell('Thorax',(0,0,4.1),3.85,2.26,2.14,sand,.22)
for z,w in [(2.96,.68),(3.46,.91)]:
    slab('Abdominal plate',(0,-.72 if z<3 else -.88,z),[(-w,.32),(w,.32),(.55,-.17),(0,-.42),(-.55,-.17)],.48,sand,.06)
def mirror(points,side):return [(side*x,z) for x,z in points]
for side in (-1,1):
    slab('Pectoral',(0,-.85,4.15),mirror([(0,.53),(1.62,.83),(1.56,-.05),(.18,-.95),(0,-.8)],side),.79,brown,.14)
    slab('Turquoise channel',(0,-1.28,4.22),mirror([(.06,-.42),(1.44,.6),(1.4,.15),(.12,-.76)],side),.22,jade,.055)
slab('Chest crest',(0,-1.32,4.22),[(-1.36,.69),(0,.09),(1.36,.69),(.94,.05),(0,-.62),(-.94,.05)],.46,cream,.085)
slab('Keystone',(0,-.95,2.25),[(-.46,.31),(.46,.31),(.28,-.33),(-.28,-.33)],.41,light,.09)
box('Inlay',(0,-1.19,2.29),(.43,.13,.4),jade,.06)
ball('Glint',(0,-1.28,2.29),(.09,.035,.09),cream)
for k,label in [(-1,'Left'),(1,'Right')]:
    joint=empty('Rear'+label,(k*.83,.08,2.26),root)
    bone('Thigh',(k*.7,.04,2.31),(k*1.52,.14,1.29),1.24,1.26,brown)
    shell('Kneecap',(k*1.48,-.44,1.53),.87,.61,.79,light,.11,rot(k*13))
    shell('Knee',(k*1.47,0,1.46),1.18,1.3,1.18,sand,.17)
    bone('Ankle',(k*1.52,.14,1.45),(k*1.78,.16,.35),1.13,1.13,deep)
    shell('Heel',(k*1.77,.04,.33),1.62,1.68,.66,light,.11)
    for j in (-1,0,1):box('Toe',(k*1.77+j*.51,-.7,.29),(.54,.76,.58),sand if j else light,.12)
    joint=empty('Arm'+label,(k*1.91,0,4.62),root)
    ball('Shoulder',(k*1.91,0,4.62),(1.05,1,1.05),dark)
    bone('Upper arm',(k*1.94,0,4.61),(k*3.18,-.38,3.02),1.64,1.63,brown,.18)
    shell('Mantle',(k*2.43,-.21,4.74),2.27,2.22,1.69,sand,.16,rot(-k*18))
    shell('Shoulder guard',(k*2.11,-.87,4.83),1.45,1.32,1.55,light,.14,rot(-k*17))
    box('Raised stud',(k*2.09,-1.58,5.06),(.62,.21,.56),cream,.072,-k*17)
    shell('Shoulder ridge',(k*2.85,-.82,4.79),.95,1.29,1.35,sand,.115,rot(-k*22))
    ball('Elbow',(k*3.08,-.46,3.09),(.81,.8,.8),dark)
    elbow=Vector((k*3.08,-.44,3.22));palm=Vector((k*3.57,-1.59,.62))
    axis=elbow-palm;q=axis.to_track_quat('Z','Y')
    shell('Bracer',palm+axis*.55,2.03,1.99,2.29,jade,.15,q)
    for a in range(0,360,45):
        radial=Quaternion((0,0,1),radians(a))
        shell('Golden strut',palm+axis*.55+q@(radial@Vector((0,-.99,0))),.29,.22,1.39,light,.05,q@radial)
    for a in (0,90,180,270):
        radial=Quaternion((0,0,1),radians(a))
        shell('Inlaid band',palm+axis*.56+q@(radial@Vector((0,-1.10,0))),.13,.053,1.2,cream,.024,q@radial)
    for t in (.88,.23):
        center=palm+axis*t
        shell('Cuff',center,2.28,2.23,.72,light,.095,q)
        for a in range(0,360,45):
            radial=Quaternion((0,0,1),radians(a))
            shell('Cuff tile',center+q@(radial@Vector((0,-1.09,0))),.92,.39,.76,sand if a%90 else light,.068,q@radial)
    shell('Hand',(k*3.58,-1.57,.68),2.18,1.87,1.36,brown,.19)
    for j in (-1,0,1):
        shell('Knuckle',(k*3.55+j*.61,-2.03,.61984),.73,1.32,1.21,sand if j else light,.13,rot(j*4))
    shell('Thumb',(k*2.78,-1.95,.79),.69,1.13,.98,brown,.16,rot(-k*25))
joint=head=empty('Head',(0,-.78,4.97),root)
shell('Cranium',(0,-.91,5.2),1.94,1.59,1.59,light,.21)
for k in (-1,1):
    drum('Temple',(k*.88,-1.07,5.18),.31,.47,brown)
    drum('Temple ring',(k*.88,-1.33,5.18),.21,.12,cream)
    shell('Cheek',(k*.68,-1.48,5.03),.52,.66,.78,sand,.11,rot(k*13))
    slab('Eye recess',(0,-1.74,5.33),mirror([(.03,.02),(.78,.36),(.71,-.16),(.34,-.24),(.1,-.14)],k),.23,black,.055)
    ball('Eye',(k*.405,-1.878,5.31),(.111,.057,.089),eye)
    ball('Pupil',(k*.391,-1.934,5.325),(.035,.012,.054),deep)
    slab('Brow',(0,-1.72,5.4),mirror([(0,-.12),(.82,.25),(.65,.52),(.04,.21)],k),.52,light,.064)
slab('Crown',(0,-1.46,5.84),[(-.66,.04),(-.32,.19),(.32,.19),(.66,.04),(0,-.35)],.54,sand,.085)
shell('Nose',(0,-1.93,5.08),.58,.41,.3,brown,.052)
for k in (-1,1):ball('Nostril',(k*.135,-2.122,5.085),(.078,.026,.035),black)
box('Mouth cavity',(0,-1.53,4.61),(1.05,.72,.67),black,.19)
slab('Muzzle',(0,-1.89,4.91),[(-.62,-.16),(-.46,.12),(.46,.12),(.62,-.16),(0,-.075)],.39,light,.06)
for k in (-1,1):
    slab('Canine',(k*.36,-1.958,4.77),[(-.092,.08),(.092,.08),(0,-.16)],.15,ivory,.035)
joint=jaw=empty('Jaw',(0,-1.15,4.72),head)
slab('Chin',(0,-1.78,4.56),[(-.66,.11),(0,.25),(.66,.11),(.46,-.23),(-.46,-.23)],.67,sand,.09)
box('Lower lip',(0,-1.77,4.734),(1.03,.56,.105),black,.04)
ball('Tongue',(0,-1.849,4.799),(.35,.18,.067),red)
for k in (-1,1):
    bone('Jaw hinge',(k*.51,-1.16,4.73),(k*.51,-1.82,4.52),.31,.42,brown,.065)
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
for p,energy,size,color in [((-18,-24,36),12300,19,(1,.89,.71)),((20,-14,23),6850,16,(.82,.91,1)),((4,10,30),15900,15,(1,.81,.57))]:
    b.ops.object.light_add(type='AREA',location=p)
    o=b.context.object;o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,10))
b.ops.object.camera_add(location=(-33,-57,14))
s.camera=b.context.object
aim(s.camera,(0,0,10.9))
s.camera.data.type='ORTHO'
s.camera.data.ortho_scale=32.8
s.camera.data.clip_end=1200
s.render.engine='CYCLES'
s.cycles.samples=6 if len(sys.argv)>1 else 14
s.cycles.use_denoising=True
s.render.resolution_x=1440;s.render.resolution_y=1152
s.render.resolution_percentage=int(sys.argv[1]) if len(sys.argv)>1 else 100
s.view_settings.look='AgX - Medium High Contrast'
b.ops.object.select_all(action='DESELECT')
jaw.select_set(True);b.context.view_layer.objects.active=jaw
b.context.preferences.filepaths.save_version=0
s.render.filepath='//SandPreview.png'
b.ops.wm.save_as_mainfile(filepath=str(out/'SandColossus.blend'),compress=True)
for f,name in [(1,'Rest'),(18,'Chase')]:
    s.frame_set(f)
    s.render.filepath=str(out/('Sand'+name+'.png'))
    b.ops.render.render(write_still=True)
