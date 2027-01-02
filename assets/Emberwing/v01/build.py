"""Build Emberwing in a fresh Blender 4.3 background process."""
import bpy as b, bmesh, numpy as np, sys
from mathutils import Vector as V
from math import sin,cos,pi
from pathlib import Path
from PIL import Image
assert b.app.background and b.app.version[:2]==(4,3)
b.ops.wm.read_factory_settings(use_empty=True)
out=Path(__file__).resolve().parent
sc=b.context.scene
sc.unit_settings.system='METRIC'
sc.render.fps=24
U=.002
def pt(v): return V(v)*U
bones={}
def joint(n,p,parent='Body'):
    bones[n]=(pt(p),parent)
    return n
joint('Root',(0,0,0),None)
joint('Body',(0,0,115),'Root')
H=joint('Head',(0,-54,132))
A=joint('Abdomen',(0,48,130))
F=joint('Crest',(0,-95,180),H)
# shared gradient strips with a margin on all sides
colors=['1b1420 504763','281417 713322','431e14 994e2b','110e18 382433','ce5312 ffd355','fa7900 ffb607','ff9300 d13504','ffff0a ff6200','ffff42 ff8000','fff9c9 ffffff','251624 493244','442037 a35330']
mesh=[]
def make(n,owner,c,vs,fs,bev=1.4):
    m=b.data.meshes.new(n)
    m.from_pydata([pt(x) for x in vs],[],fs)
    o=b.data.objects.new(n,m)
    sc.collection.objects.link(o)
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    if bev:
        mod=o.modifiers.new('Edge light','BEVEL')
        mod.width=bev*U
        mod.segments=2 if bev>=1.9 else 1
        mod.angle_limit=.52
        mod.harden_normals=True
        b.context.view_layer.objects.active=o
        b.ops.object.modifier_apply(modifier=mod.name)
    m=o.data
    if owner.startswith('Tibia'):
        low=min(v.co.z for v in m.vertices)
        for v in m.vertices: v.co.z-=low
    g=o.vertex_groups.new(name=owner)
    g.add(list(range(len(m.vertices))),1,'REPLACE')
    uv=m.uv_layers.new(name='Pigment')
    zz=[v.co.z for v in m.vertices]
    for poly in m.polygons:
        normal=poly.normal
        axes=sorted(range(3),key=lambda k:abs(normal[k]))
        for i in poly.loop_indices:
            v=m.vertices[m.loops[i].vertex_index].co
            a=(v[2]-min(zz))/(max(zz)-min(zz))
            if c in (6,7,8): a=max(0,min(1,(abs(v.x/U)-70)/185))
            uv.data[i].uv=((c+.5+v[axes[0]]*.68)/len(colors),.06+.83*a+.07*v[axes[1]]+.019*v[axes[0]])
    mesh.append(o)
    return o
def rings(n,o,c,rows,bev=1.4):
    k=len(rows[0])
    N=len(rows)*k
    fs=[list(range(k)),list(range(N-k,N))]
    for i in range(0,N-k,k):
        for j in range(k):
            a=i+j
            d=i+(j+1)%k
            fs.append([a,d,d+k,a+k])
    return make(n,o,c,sum(rows,[]),fs,bev)
def tube(n,o,c,path,k=10,bev=1.25,ref=(0,1,0)):
    rows=[]
    for i,(*xyz,r) in enumerate(path):
        t=(V(path[min(i+1,len(path)-1)][:3])-V(path[max(0,i-1)][:3])).normalized()
        x=t.cross(V(ref)).normalized()
        y=t.cross(x)
        rows.append([V(xyz)+float(r)*(x*cos(j*2*pi/k+pi/k)+y*sin(j*2*pi/k+pi/k)) for j in range(k)])
    return rings(n,o,c,rows,bev)
def shell(n,o,c,path,k=14):
    return rings(n,o,c,[[(w*cos(t),y,z+h*sin(t)) for t in [2*pi*j/k+pi/2 for j in range(k)]] for y,z,w,h in path],2)
def panel(n,o,c,points,depth,bevel=1):
    return rings(n,o,c,[[V(p)+V(depth)*s for p in points] for s in (0,1)],bevel)
shell('Thorax','Body',1,[(-78,125,48,40),(-42,128,77,64),(17,130,83,69),(63,126,71,59),(83,120,51,45)])
shell('Collar','Body',2,[(-58,133,73,57),(-50,135,80,63),(-6,135,86,68),(0,132,82,65)])
shell('Core',A,3,[(35,123,65,50),(88,118,66,53),(139,105,46,42),(175,88,12,11)])
for i,(y,z,w,h) in enumerate([(38,127,82,68),(81,119,71,59),(120,107,56,48)]):
    shell('Tergite',A,1,[(y-9,z,w*.86,h*.86),(y+3,z,w,h),(y+31,z-5,w*.94,h*.93),(y+47,z-10,w*.78,h*.76)])
    # Raised V edge following the curve of each abdominal plate
    for side in (-1,1):
        tube('Keel',A,2,[(side*w*.93*sin(a),y+30-8*sin(a),z-4+h*.94*cos(a),2.2) for a in (0,.45,.9,1.35,1.8)],6,.45)
shell('Tip',A,1,[(147,101,39,35),(166,86,33,30),(187,62,14,13),(195,47,2,2)])
shell('Mask',H,0,[(-174,132,15,29),(-165,135,45,49),(-141,137,65,60),(-105,139,72,64),(-70,138,68,58),(-45,132,47,43)],16)
# One uninterrupted cross-section sweep, including the two temple caps.
band=[(0,-186,107,21,0,15),(36,-180,114,21,-4,16),(55,-167,119,21,-9,14),(68,-148,124,20,-13,10),(75,-128,131,17,-14,5),(76,-116,139,11,-12,0),(75,-111,144,5,-8,0)]
rows=[]
for s in (-1,1):
    for x,y,z,h,dx,dy in (band[:0:-1] if s<0 else band):
        rows.append([(s*x,y,z),(s*(x+dx),y+dy,z+1),(s*(x+dx),y+dy,z+h),(s*x,y,z+h)])
visor=rings('Sun visor',H,4,rows,2.15)
for s,side in [(-1,'R'),(1,'L')]:
    def p(x,y,z):return (x*s,y,z)
    def path(rows):return [(s*x,y,z,r) for x,y,z,r in rows]
    panel('Brow plate',H,0,[p(.9,-180,136),p(15,-175,160),p(32,-153,177),p(18,-139,194),p(.9,-158,181)],(0,12,0),1.1)
    panel('Nasal shield',H,10,[p(0,-181,128),p(13,-179,151),p(0,-182,153)],(0,9,0),.65)
    horn=path([(43,-105,171,19),(57,-104,189,22),(70,-99,216,19),(71,-92,241,16),(63,-83,264,13),(49,-72,282,9),(32,-61,291,5),(18,-48,295,1.3)])
    smooth=[]
    for j in range(len(horn)-1):
        a,b1,c,d=[np.array(horn[min(len(horn)-1,max(0,j+q))]) for q in (-1,0,1,2)]
        smooth.extend([b1,(-a+9*b1+9*c-d)/16])
    tube('Horn',H,0,smooth+[horn[-1]],12,.6)
    for i in (1,2,4):
        a,r=V(horn[i][:3]),horn[i][3]
        t=(V(horn[i+1][:3])-V(horn[i-1][:3])).normalized()
        tube('Horn ridge',H,10,[(*(a-t*2),r+.3),(*a,r+.85),(*(a+t),r+.4)],10,.38)
    tube('Cinder edge',H,4,path([(45,-104,196,7),(55,-100,220,7),(58,-93,242,5),(52,-84,263,4),(41,-73,282,1)]),8,.5)
    tube('Horn spur',H,4,path([(57,-93,238,7),(43,-95,250,1)]),7,.6)
    # inset, canted eye and double catchlight
    for c,r,d in [(3,1.33,0),(5,1,2.3),(9,.26,5)]:
        rows=[]
        for f,dep in [(1,0),(.84,3),(.45,5),(.12,5.6)]:
            ring=[]
            for j in range(16):
                t=j*pi/8
                x=31+16*r*f*cos(t)
                z=155+(4 if c==9 else 0)+r*f*(12*sin(t)+(0 if c==9 else 7)*cos(t)+1.5*cos(2*t))
                ring.append(p(x,-174+.59*(x-27)+.29*(z-155)-d-dep,z))
            rows.append(ring)
        rings('Lens',H,c,rows,.42)


    jaw=joint('Mandible.'+side,p(31,-145,104),H)
    tube('Fang',jaw,1,path([(31,-145,101,10),(35,-166,86,17),(34,-176,75,14),(29,-183,62,9),(24,-187,54,2)]))
    panel('Cheek',H,4,[p(16,-176,80),p(18,-177,98),p(28,-173,106),p(48,-161,111),p(42,-165,102),p(26,-175,96)],(0,10,0),1.45)

    panel('Scute','Body',1,[p(73,-57,187),p(82,-16,183),p(92,-12,136),p(83,-58,139)],(-s*17,0,0),2)
    panel('Insignia','Body',4,[p(82,-50,167),p(89,-24,164),p(90,-23,159),p(83,-46,162)],(-s*6,0,0),1.5)
    for j,(y,dy,x) in enumerate([(-60,-71,107),(0,6,138),(53,79,168)]):
        a=p(57,y,112)
        knee=p(x-(32 if j==0 else 42),y+dy*.52,108)
        ankle=p(x-(15 if j==0 else 24),y+dy,63)
        tip=p(x,y+dy*1.25,0)
        hip=joint('Coxa'+str(j)+side,a)
        thigh=joint('Femur'+str(j)+side,knee,hip)
        foot=joint('Tibia'+str(j)+side,ankle,thigh)
        def limb(o,c,a,b,radii):
            return tube(o,o,c,[(*V(a).lerp(V(b),f),r) for f,r in radii],9,1.3,(0,0,1) if o==hip else (0,1,0))
        limb(hip,1,a,knee,[(-.2,12),(.25,17),(.91,16),(1.16,11)])
        limb(thigh,0,knee,ankle,[(-.12,11),(.12,16),(.75,18),(1.04,14)])
        limb(foot,2,ankle,tip,[(-.1,10),(.14,14),(.6,10),(.96,4),(1,1.3)])
    for upper in [True,False]:
        def wing(x,z): return p(x,4+(.74*(x-70)+.63*(z-147) if upper else 9+.96*(x-70)+.59*(z-143)),z)
        name=joint(('Flare.' if upper else 'Fan.')+side,wing(70,149))
        if upper:
            outline=[(60,146),(86,193),(119,245),(159,279),(172,295),(176,318),(186,310),(192,296),(195,275),(204,292),(212,270),(214,253),(211,238),(200,210),(162,182),(98,148)]
            cells=[[(76,153),(97,206),(123,240),(130,211)],[(126,244),(167,283),(177,307),(185,294),(175,251),(135,216)],[(81,151),(135,206),(155,202),(151,184)],[(139,211),(178,248),(192,242),(204,263),(204,237),(193,214),(158,188)]]
        else:
            outline=[(60,144),(122,177),(183,190),(206,190),(222,201),(237,224),(240,210),(239,185),(234,167),(225,152),(217,144),(191,139),(215,130),(195,115),(167,110),(140,120),(130,115),(92,130)]
            cells=[[(75,145),(154,179),(194,185),(180,159)],[(181,158),(201,183),(218,193),(233,210),(230,174),(213,149)],[(85,136),(119,144),(137,124)],[(121,149),(158,155),(171,144),(148,124)],[(152,122),(177,142),(204,129),(187,118),(166,116)]]
        panel(name,name,6,[wing(*v) for v in outline],(0,10,0),2)
        for i,cell in enumerate(cells):
            for face in [-1,1]:
                rim=[V(wing(*v))+V((0,5+4*face,0)) for v in cell]
                mid=sum(rim,V())/len(rim)
                rings('Ember',name,8-i%2,[[mid+(v-mid)*scale+V((0,depth*face,0)) for v in rim] for scale,depth in [(1,0),(.955,4),(.88,6)]],.8)
        if upper:
            for x,z,d in [(168,258,5),(166,214,2.8),(159,249,1.8)]:
                a=V(wing(x,z))
                tube('Glint',name,5,[(*(a+V((0,-5,0))),d),(*(a+V((0,-10,0))),d*.65)],8,.5,(0,0,1))
        else:
            panel('Spark',name,8,[V(wing(*v))+V((0,-8,0)) for v in [(158,130),(168,151),(180,150),(170,129)]],(0,6,0),1.4)
# The three curved plumes share a pivot at the crown.
tube('Crest lobe',F,7,[(-13,-92,188,10),(-20,-88,207,10),(-25,-83,222,3),(-24,-85,230,1)],9,.5)
tube('Crest flare',F,6,[(9,-83,190,13),(22,-75,208,10),(27,-62,225,2)],9,.5)
tube('Pilot flame',F,6,[(0,-86,185,18),(-3,-83,204,23),(0,-75,221,18),(11,-60,235,12),(14,-54,246,7),(12,-56,257,1)],11,.65)
tube('Heart',F,8,[(0,-103,194,13),(-4,-102,209,14),(1,-95,220,10),(12,-76,231,1)],9,.6)

# one packed atlas
mat=b.data.materials.new('Charcoal and wildfire')
mat.use_nodes=True
nodes=mat.node_tree.nodes
bs=nodes.get('Principled BSDF')
h,w=512,768
grain=np.random.default_rng(9).normal(0,1.45,(h,w,1))
maps={key:np.zeros((h,w,3)) for key in ['BaseColor','Emission','Roughness']}
for i,pair in enumerate(colors):
    lo,hi=[np.array(list(bytes.fromhex(x))) for x in pair.split()]
    strip=slice(i*64,i*64+64)
    maps['BaseColor'][:,strip]=np.linspace(hi,lo,h)[:,None,:]+grain[:,strip]
    maps['Emission'][:,strip]=maps['BaseColor'][:,strip]*{5:.48,6:.19,7:.42,8:.58,9:1}.get(i,0)
    maps['Roughness'][:,strip]=(68 if i==5 else 99 if i>=4 else 121)+grain[:,strip]*3
for i,(key,data) in enumerate(maps.items()):
    file=out/(key+'.png')
    Image.fromarray(np.clip(data,0,255).astype('uint8')).save(file)
    node=nodes.new('ShaderNodeTexImage')
    node.location=(-580,320-330*i)
    node.image=b.data.images.load(str(file))
    if i==2: node.image.colorspace_settings.name='Non-Color'
    node.image.pack()
    mat.node_tree.links.new(node.outputs[0],bs.inputs[['Base Color','Emission Color','Roughness'][i]])
bs.inputs['Emission Strength'].default_value=1
b.ops.object.select_all(action='SELECT')
b.context.view_layer.objects.active=mesh[0]
b.ops.object.join()
body=b.context.object
body.name='Emberwing.Shell'
body.data.materials.append(mat)
arm=b.data.armatures.new('Emberwing')
rig=b.data.objects.new('Emberwing',arm)
sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig
rig.select_set(True)
b.ops.object.mode_set(mode='EDIT')
for n,(v,parent) in bones.items():
    bone=arm.edit_bones.new(n)
    bone.head=v
    bone.tail=v+V((0,.046,0))
    if parent:bone.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
body.parent=rig
body.modifiers.new('Exoskeleton','ARMATURE').object=rig
arm.display_type='STICK'
rig['JawOpen']=0.
rig.id_properties_ui('JawOpen').update(min=0,max=1)
for sign,side in [(-1,'R'),(1,'L')]:
    bone=rig.pose.bones['Mandible.'+side]
    bone.rotation_mode='XYZ'
    d=bone.driver_add('rotation_euler',1).driver
    var=d.variables.new()
    var.name='gape'
    var.targets[0].id=rig
    var.targets[0].data_path='["JawOpen"]'
    d.expression=f'{-sign*.52}*gape'
def key(n,r):
    q=rig.pose.bones[n]
    q.rotation_mode='XYZ'
    q.rotation_euler=r
    q.keyframe_insert('rotation_euler',frame=f)
def move(n,v):
    q=rig.pose.bones[n]
    q.location=pt(v)
    q.keyframe_insert('location',frame=f)
for f in range(1,122):
    phase=(f-1)*pi/12
    hit=max(0,1-abs(f-37)/9)
    flight=min(1,max(0,(f-71)/9),max(0,(105-f)/9))
    gait=min(1,max(0,(f-46)/3),max(0,(76-f)/3))
    recoil=max(0,1-abs(f-112)/5)
    rig['JawOpen']=hit
    rig.keyframe_insert('["JawOpen"]',frame=f)
    move('Body',(0,-13*hit,56*flight))
    key(H,(.09*sin(phase)-.22*hit+.14*recoil,0,0))
    key(F,(0,.09*sin(phase*2),0))
    key(A,(.05*sin(phase)+.16*flight,0,0))
    for sign,side in [(-1,'R'),(1,'L')]:
        flap=.055*sin(phase)+flight*.62*sin(phase*4)
        for n,amt in [('Flare.',1),('Fan.',.76)]:
            key(n+side,(0,sign*(flap*amt-hit*.23),0))
        for j in range(3):
            a=sign*(-1)**j
            lift=max(0,a*cos(phase))*gait
            move('Coxa'+str(j)+side,(0,-10*a*sin(phase)*gait,12*lift))
            key('Femur'+str(j)+side,(0,-sign*(.15*lift+.46*flight),0))
            key('Tibia'+str(j)+side,(.32*flight,0,0))
sc.frame_end=121
sc.frame_set(1)
for n,f in [('Rest',1),('Strike',37),('Tripod',49),('Flight',81),('Recoil',112)]:
    sc.timeline_markers.new(n,frame=f)
rig.animation_data.action.name='Emberwing | Motion check'
sc.render.engine='CYCLES'
sc.cycles.samples=5 if "final" in sys.argv else 2
sc.cycles.use_denoising=True
sc.view_settings.view_transform='Khronos PBR Neutral'
sc.world=b.data.worlds.new('Sky')
sc.world.color=(.21,.22,.26)
def aim(o,target):
    o.rotation_euler=(pt(target)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,watt,size,color in [((-1,-1.3,1.8),68,1.1,(1,.89,.76)),((1,-1,.8),34,1,(.8,.88,1)),((.4,1,1.4),90,.8,(1,.75,.52))]:
    b.ops.object.light_add(type='AREA',location=pos)
    l=b.context.object
    l.data.energy=watt*.52
    l.data.size=size
    l.data.color=color
    aim(l,(0,0,140))
b.ops.mesh.primitive_plane_add(size=200)
floor=b.context.object
floor.name='Studio'; floor.scale=(.017,.017,.017); sc.render.film_transparent=True; floor.hide_render=True; sc.cycles.max_bounces=2
b.ops.object.camera_add()
cam=b.context.object
cam.data.type='ORTHO'
sc.camera=cam
def view(n,pos,f=1,target=(0,0,156),width=553):
    sc.frame_set(f)
    cam.location=pt(target)+V(pos)
    aim(cam,target)
    cam.data.ortho_scale=width*U
    sc.render.resolution_x=540 if draft else (1024 if n=="Hero" else 720)
    sc.render.resolution_y=int(sc.render.resolution_x*.8)
    sc.render.filepath=str(out/(n+'.png'))
    b.ops.render.render(write_still=True)
draft='final' not in sys.argv
view('Hero',(.36,-1,.13),target=(44,0,157),width=573)
view("Front",(0,-1,.065))
view('Side',(1,0,.07),target=(0,15,156),width=498)
view('Cheek',(.73,-1,.08),37,target=(0,-139,139),width=253)
if draft: sys.exit(0)
view('Rear',(0,1,.11))
view('RearQuarter',(.34,1,.18),target=(-38,0,155),width=550)
view('Top',(0,-.5,1),target=(0,38,156),width=638)
view('Face',(.17,-1,.15),target=(0,-139,146),width=277)
view('Strike',(.33,-1,.16),37,width=732)
view('Flight',(.42,-1,.28),83,target=(24,0,207),width=752)
view('Stride',(.55,-1,.2),55,width=738)
# Height gauge in metres
sil=[(0,0),(.16,0),(.18,.78),(.21,1.3),(.26,.91),(.33,.9),(.24,1.46),(.10,1.54),(.07,1.59),(.106,1.69),(.075,1.78),(0,1.8)]
sil[0:1]=[(0,.81),(.08,0)]
gauge=panel('Scale only','Root',0,[(-506+x*500,0,z*500) for x,z in sil+ [(-x,z) for x,z in sil[-2:0:-1]]],(0,30,0),0)
b.context.view_layer.update(); assert abs(gauge.dimensions.z-1.8)<.001
view('Scale',(0,-1,.001),target=(-178,0,450),width=1270)
b.data.objects.remove(gauge,do_unlink=True)
sc.frame_set(1)
cam.location=pt((44,0,157))+V((.36,-1,.13))
aim(cam,(44,0,157))
cam.data.ortho_scale=573*U
sc.render.filepath='//Hero.png'
b.ops.object.select_all(action='DESELECT')
rig.select_set(True)
body.select_set(True)
b.context.view_layer.objects.active=rig
sc.render.resolution_x=1400
sc.render.resolution_y=1120
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(out/'Emberwing.blend'))
b.ops.export_scene.gltf(filepath=str(out/'Emberwing.glb'),use_selection=True,export_animation_mode='SCENE',export_force_sampling=True)
