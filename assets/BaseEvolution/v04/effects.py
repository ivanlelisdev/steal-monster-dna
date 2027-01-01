"""Add animated emission layers to V03, retaining the editable set."""
import bpy as b, sys, hashlib, random
from pathlib import Path
from math import sin, cos, tau, pi
root=Path(__file__).resolve().parent
ice=(.04,.83,1)
gold=(1,.43,.034)
mint=(.41,1,.036)
violet=(.64,.12,1)
fire=(1,.084,.008)
white=(1,.93,.63)
palette=[ice,mint,gold,fire,ice,ice,fire,mint,ice,violet,gold,violet]

def sprite(color,kind):
    key=color,kind
    if key in shapes:return shapes[key]
    mesh=b.data.meshes.new(kind)
    mat=b.data.materials.new(kind)
    mat.use_nodes=True
    tree=mat.node_tree
    tree.nodes.clear()
    def node(t):return tree.nodes.new('ShaderNode'+t)
    link=tree.links.new
    emission=node('Emission')
    attr=node('VertexColor')
    attr.layer_name='Radiance'
    link(attr.outputs[0],emission.inputs[0])
    add=node('AddShader')
    link(node('BsdfTransparent').outputs[0],add.inputs[0])
    link(emission.outputs[0],add.inputs[1])
    link(add.outputs[0],node('OutputMaterial').inputs[0])
    profile=[(.002,4),(.09,3),(.16,.76),(.34,.24),(.62,.06),(1,0)]
    if kind=='Mist':profile=[(.002,.14),(.35,.082),(.68,.036),(1,0)]
    if kind=='Bubble':profile=[(.002,.025),(.68,.06),(.8,.88),(.9,.23),(1,0)]
    if kind=='Halo':profile=[(.002,.59),(.25,.42),(.57,.15),(1,0)]
    if kind=='Orbit':profile=[(.001,0),(.89,0),(.976,2.75),(1,0)]
    verts=[];faces=[];values=[]
    N=48
    for r,p in profile:
        for j in range(N):
            a=j*tau/N
            d=r/(1+4*abs(sin(a*2))) if kind=='Glint' else r
            verts.append((d*cos(a),0,d*sin(a)))
            values.append((*[c*p*(1 if kind in ("Orbit","Bubble") else 2) for c in color],1))
            k=len(verts)-1;l=k+1 if j<N-1 else k-N+1
            if k>=N:faces.append((k-N,k,l,l-N))
    mesh.from_pydata(verts,[],faces)
    layer=mesh.color_attributes.new(name='Radiance',type='FLOAT_COLOR',domain='POINT')
    for a,v in zip(layer.data,values):a.color=v
    mesh.materials.append(mat)
    shapes[key]=mesh
    return mesh

def fx(label,x,y,z,color,r,kind='Spark',dx=0,dz=0,wave=0,ratio=1,speed=1,phase=None,angle=0,orbit=0):
    o=b.data.objects.new(label,sprite(color,kind))
    group.objects.link(o)
    o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
    if phase is None:phase=random.random()
    for frame in range(49):
        t=(speed*frame/48+phase)%1
        moving=dx or dz
        f=sin(pi*t)**2 if moving else .78+.22*cos(t*tau)
        if kind=='Glint':f=f**2
        u=x+dx*t+wave*sin(t*tau)+orbit*cos(t*tau)
        v=z+dz*t+orbit*.34*sin(t*tau)
        # Compensate for the front glass depth relative to the chamber axis.
        if label in ('Culture bubbles','Helix scanner','Scan spill','Chamber glow'):
            u+=(u-s.camera.location.x)*y/93
            v+=(v-s.camera.location.z)*y/93
        o.location=(u,y+offset,v)
        o.scale=(r*f,1,ratio*r*f)
        o.rotation_euler=(-.146,angle+(.35*sin(t*tau) if kind=='Glint' else 0),0)
        for path in ('location','scale','rotation_euler'):o.keyframe_insert(data_path=path,frame=frame+1)

def animate(n):
    rand=random.uniform
    tint=palette[n-1]
    for x in (16.54,23.46):
        for j in range(10):
            fx('Culture bubbles',x+rand(-1.95,1.95),-3,2.51,ice,rand(.055,.18),'Bubble',dz=5.84,wave=.17,phase=j*.1+rand(0,.08))
        fx('Helix scanner',x,-3.15,2.53,tint,2.22,'Orbit',dz=5.48,ratio=.102,phase=.47 if x<20 else .33)
        fx('Scan spill',x,-3.16,2.53,tint,2.87,'Mist',dz=5.48,ratio=.39,phase=.47 if x<20 else .33)
        fx('Chamber glow',x,-3,2.59,tint,2.74,'Halo',ratio=.23)
    posts=(-30,-22,-14,-6,6) if n==1 else (-31,-24,-16,-6.7,6.7)
    for i,x in enumerate(posts):
        gate=abs(x)<8
        z=6.6 if gate else 5.76
        if n==1:
            fx('Research pulse',x,-2,3.55 if gate else 2.91,ice,1.35,'Halo',phase=-i*.15)
        if n==2:
            for j in range(7):
                fx('Canopy firefly',x+rand(-2.2,2.2),-2.4,rand(1,6),white if j%2 else mint,rand(.23,.52),dz=2,wave=.59)
            if gate:fx('Lantern',x,-2,4.86,gold,1.7,'Halo')
        if n==3:
            if gate:
                fx('Power grille',x,-2.2,3.91,gold,1.4,'Halo',ratio=1.46,speed=2)
                continue
            x*=.986
            z=6.29
            fx('Beacon',x,-1,z+.24,gold,1.7,'Halo',speed=3,phase=.2*i)
            fx('Rotating lens',x-.72,-1.44,z+.36,white,.56,dx=1.44,ratio=2.3,speed=3,phase=.2*i)
        if n==5:
            for j in range(6):fx('Air release',x+rand(-1,1),-1.98,z-.23,ice,rand(.1,.27),'Bubble',dz=3.34,wave=.23)
            fx('Porthole light',x,-2,z-.3,ice,1.32,'Halo')
        if n==6:
            fx('Crystal glint',x+.42,-2,z+1,white,1.06,'Glint',speed=2)
        if n==7:
            for j in range(9):fx('Cinder',x+rand(-1.9,1.9),-2.5,rand(.4,5.2),gold if j%2 else fire,rand(.15,.43),dz=rand(2,5),wave=.33,ratio=1.7)
            fx('Magma seam',x,-2.43,2.9,fire,1.89,'Mist',ratio=2)
        if n==8:
            fx('Reagent',x,-2.43,3,mint,1.25,'Halo',ratio=2)
            for j in range(4):fx('Vent vapor',x,-1,z+.07,mint,1.48,'Mist',dx=.79,dz=3.38,wave=.38,phase=j*.25)
        if n==9:
            fx('Tesla field',x,-1,z+1.83,ice,1.54,'Halo',speed=4)
            for d in (-1,1):fx('Corona',x,-1,z+1.91,ice,.52,dx=d*1.61,dz=.52,wave=.1,speed=5)
        if n in (10,12):
            for j in range(6):
                fx('Satellite',x,-2.32,z+1.22,gold if n==10 else ice,.51*(1-j*.13),orbit=2.1,phase=i*.26-j*.021)
            fx('Core',x,-2.25,z+1.23,violet,1.9,'Halo')
        if n in (11,12):
            for j in range(7):fx('Ascension',x+rand(-1.96,1.96),-4.6,rand(.2,6.5),white if n==11 else violet,rand(.32,.84),'Glint',dz=3.33,wave=.33)
            fx('Crown flash',x,-3.53,z+1.44,white if n==11 else ice,1.36,'Glint')
    if n in (4,7,9):
        for i,(a,c) in enumerate(zip(posts[:3],posts[1:])):
            for z in (2,4.05):
                for j in range(3):
                    fx('Rail current',a+1,-1.18,z+.08,(1,.78,.41) if n==4 else tint,1.55-j*.31,'Spark',dx=c-a-2,ratio=.28,speed=3,phase=-i*.29-j*.062)
    if n==6:
        for j in range(90):fx('Flurry',rand(-32,30),-3.7,rand(3.5,12),(.65,.92,1),rand(.09,.3),dx=2,dz=-4,wave=.31)
        for x in (*posts,13,26):
            fx('Frost mist',x,-3,.86,ice,3,'Mist',ratio=.38,wave=.74)
    if n>=10:
        for x in (16.54,23.46):
            for j in range(9):fx('Crown dust',x+rand(-3,3),-3.5,rand(1,8),white if n!=12 else violet,.69,'Glint',dz=2.38,wave=.22)

for n in map(int,sys.argv[sys.argv.index('--')+1:]):
    src=root.parent/'v03'/f'L{n:02}.blend'
    b.ops.wm.open_mainfile(filepath=str(src))
    s=b.context.scene
    s['baseline']=src.name
    s['sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
    s['original_objects']=len(s.objects)
    offset=0 if n==1 else -24
    group=b.data.collections.new('04 • Animated effects')
    s.collection.children.link(group)
    shapes={}
    random.seed(n)
    animate(n)
    s.frame_start=1;s.frame_end=48;s.render.fps=24
    s.frame_set(1)
    s.render.filepath=f'//L{n:02}.png'
    b.context.preferences.filepaths.save_version=0
    prefs=b.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type='OPTIX';prefs.refresh_devices()
    for d in prefs.devices:d.use=d.type=='OPTIX'
    b.ops.wm.save_as_mainfile(filepath=str(root/src.name),compress=True)
    b.ops.render.render(write_still=True)
