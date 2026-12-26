"""Background bpy 4.3: python treadmills.py 1 (or 2, 3)."""
from pathlib import Path
# Reuse the matching habitat kit's palette and modeling primitives.
exec(Path(__file__).with_name("habitat_fences.py").read_text().split("def post(t):")[0])
page=int(sys.argv[-1])
assert page in (1,2,3)
names="Sprint Rally Nitro Turbo Pulse Voltage Reactor Lunar Honeycomb Wildwood Carnival Treasure Riptide Glacier Inferno Venom Fossil Samurai Sakura Kraken Phantom Celestial Chronos Eclipse".split()
red=paint('Cherry','e32238')
orange=paint('Tangerine','ff620c')
lime=paint('Lime','8aed10')
wood=paint('Cedar','913d1e')
leaf=paint('Leaf','42ae30')
rose=paint('Sakura','ff79b5')
bone=paint('Bone','ffde9f')
rubber=paint('Belt','181925',0,.65)
palette=[(cyan,white,ice),(lime,black,hot),(blue,cyan,ice),(orange,black,amber),(violet,purple,pink),(gold,blue,ice),(violet,lime,mint),(white,navy,cyan),(gold,black,hot),(wood,leaf,chart),(red,gold,hot),(wood,gold,amber),(blue,white,cyan),(silver,cyan,ice),(charcoal,red,amber),(vine,gold,chart),(bone,wood,hot),(red,black,amber),(red,rose,pink),(plum,teal,mint),(black,vine,mint),(white,gold,hot),(navy,gold,cyan),(black,gold,indigo)]
def block(p,d,m,e=.12):
    return box('Housing',p,d,m,e)
def ball(p,r,m):
    return orb('Inset',p,(r,r,r) if isinstance(r,(int,float)) else r,m)
def bar(a,b,r,m,n=24):
    return rod('Shaft',a,b,r,m,.035,n)
def tube(p,r,m):
    return curve('Sweep',p,r,m)
def hoop(p,r,t,m,axis=0):
    o=ring('Trim',p,r,t,m)
    if axis:o.rotation_euler[axis-1]=pi/2
    return o
def blade(a,b,w,m):
    v=Vector(b)-Vector(a)
    o=ball(Vector(a)+v/2,(w,w*.48,v.length*.56),m)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
def build(i):
    a,d,g=palette[i-1]
    block((0,0,.63),(7.8,10.7,.82),rubber,.32)
    block((0,0,1),(5.8,10.4,.32),rubber)
    bar((-3,-5.12,.79),(3,-5.12,.79),.39,silver)
    for j in range(4):
        y=-4+j*2.08
        arrow=prism('Tread', [(-1.85,-.15),(0,.68),(1.85,-.15),(1.68,-.56),(0,.19),(-1.68,-.56)],1.15,1.21,g,.025)
        arrow.rotation_euler.x=pi/2
        arrow.location.y=y
    for s in (-1,1):
        x=s*3.46
        block((x,0,.93),(1.45,11,1.37),a,.36)
        block((x,0,1.59),(.86,10.4,.15),d,.07)
        block((x,-5.49,1),(.87,.1,.32),g,.05)
        block((s*4.18,0,.87),(.1,9,.16),g,.04)
        tube([(x,-2,1),(x,-2,3.45),(x,-1.55,3.87),(x,3.45,3.87),(x,4,3.35),(x,4,1)],.24,d)
        bar((x,-1.42,3.87),(x,1,3.87),.32,rubber)
        for y in (-1.45,1):bar((x,y,3.87),(x,y+.17,3.87),.34,g)
        tube([(x,3,1),(x,3,4.6),(s*2.45,3,5)],.34,a)
        side(i,s,x,a,d,g)
    block((0,3.25,5.1),(5.65,1.15,2.29),a,.38)
    block((0,2.67,5.17),(5,.27,1.63),rubber,.13)
    for j in range(7):block((-1.9+j*.27,2.51,5.36),(.16,.06,.16+j*.079),g,.025)
    for j in range(3):ball((1+j*.42,2.49,5.37),.131,[red,hot,mint][j])
    block((0,2.27,4.58),(2.5,.88,.68),black,.19)
    block((0,2.13,4.73),(2.22,.84,.47),lime,.15)
    crest(i,a,d,g)
def side(i,s,x,a,d,g):
    u=s*4.43
    if i in (2,8):
        for y in ([-3.45,3.45] if i==2 else [-3.5,0,3.5]):
            bar((x,y,1),(s*5,y,1),1,rubber)
            bar((u,y,1),(s*5.1,y,1),.72,a)
            hoop((s*5.15,y,1),.5,.09,silver,2)
            bar((u,y,1),(s*5.22,y,1),.28,steel,6)
            for k in range(12):
                t=k*pi/6
                block((s*4.56,y+sin(t),1+cos(t)),(1,.32,.16),charcoal,.05).rotation_euler.x=-t
        if i==2:
            tube([(x,2,1),(u,2,1.3),(u,2,3.15),(x,2,3.87)],.15,steel)
            for j in range(6):hoop((u,2,1.4+j*.28),.31,.115,gold)
        else:
            block((x,4,6),(3,.22,1.8),navy).rotation_euler.y=s*.3
            for j in range(-2,3):block((x+j*.48,3.85,6-s*j*.149),(.06,.06,1.78),silver,.02).rotation_euler.y=s*.3
            bar((x,4,3),(x,4,7),.13,white)
            ball((x,4,7),(.86,.86,.22),silver).rotation_euler.x=.56
            bar((x,4,7),(x,3.5,7.8),.1,cyan)
    if i==3:
        for z in (1,1.85):
            bar((u,-4,z),(u,2,z),.46,silver)
            bar((u,-4.1,z),(u,-4,z),.35,black)
            hoop((u,-4.12,z),.3,.054,g,1)
        bar((x,4,2),(x,4,7.6),.09,steel)
        for j in range(5):
            for k in range(3):block((x+s*(j+.5)*.41,4,7.3-k*.41),(.41,.14,.41),[white,black][(j+k)%2],.015)
    if i in (4,5):
        for y in ([-2.9] if i==4 else [-3,2.6]):
            if i==4:
                bar((u,y,1.59),(u,2,1.59),1.13,a)
                hoop((u,y,1.59),1,.14,silver,1)
                bar((u,y-.11,1.59),(u,y,1.59),.91,rubber)
                for k in range(9):
                    t=k*2*pi/9
                    blade((u,y-.18,1.59),(u+.85*cos(t),y-.18,1.59+.85*sin(t)),.15,steel)
                ball((u,y-.23,1.59),.36,amber)
                tube([(u,0,2),(u,3,4.6,.03)],.77,a)
            else:
                ball((u,y,1),(1.27,1.55,.78),d)
                for z in (.28,.86):hoop((u,y,z),1.19,.12,g)
    if i in (6,7):
        for z in (3.7,7.45):bar((x,4,z),(x,4,z+.43),1,black)
        bar((x,4,4),(x,4,7.5),.74 if i==7 else .35,g if i==6 else lime)
        if i==6:
            for j in range(6):hoop((x,4,4.4+j*.53),.69,.18,blue)
            ball((x,4,8),.74,silver)
            for j in range(9):block((s*4.18,-4+j,1),(.2,.44,1),black,.04).rotation_euler.x=.44
        else:
            for j in range(5):ball((x+.32*sin(j*2),3.34,4.55+j*.56),.15+j*.02,mint)
            tube([(x,4,7.8),(u,4,8.3),(s*5.3,3,6),(u,1,1)],.26,d)

    if i==9:
        for j in range(7):
            for z in (1,2.03):
                y=-4+j*1.27+(z-1)*.6
                bar((x,y,z),(u,y,z),.72,gold,6)
                bar((u,y,z),(u+s*.06,y,z),.52,amber if j%3 else wood,6)
        for j in range(2):blade((x,3,4),(s*(7-j),4,5+j*2),.95,ice)
        tube([(s,3,6),(s*1.3,3,7.5),(s*2,3,8)],.13,black)
        ball((s*2,3,8),.38,gold)
    if i==10:
        bar((x,-5.5,1),(x,5,1),.91,wood)
        bar((x,-5.6,1),(x,-5.5,1),.71,bone)
        hoop((x,-5.62,1),.39,.05,wood,1)
        tube([(x,4,1),(u,4,5),(x,4,7),(s,4,7)],.75,wood)
        for j in range(7):
            ball((s*(.53+j*.8),4,7.1+sin(j*.8)),(1.43,1.35,1.19),[leaf,lime,vine][j%3])
            blade((x,j-4,1),(s*5,j-3,2+sin(j)),.52,leaf)
        for y in (-3.7,.2,2.3):
            bar((u,y,1),(u,y,2.24),.24,bone)
            ball((u,y,2.3),(.76,.76,.5),red)
            ball((u,y-.59,2.53),.16,white)
    if i==11:
        bar((x,4,1),(x,4,7),.18,gold)
        for j in range(12):ball((u-.22*s,-4.7+j*.85,1),.21,hot)
        for j in range(4):
            xx=s*(j+.5)
            m=red if j%2 else bone
            mesh('Canvas',[(xx+dx*w,y,z+h) for y,z,w in [(2,7,.5),(3.6,7.85,.45),(4,8.94,.5)] for dx,h in [(-1,0),(1,0),(1,.25),(-1,.25)]],
                 [(0,1,2,3),(8,9,10,11)]+[(k+l,k+(l+1)%4,k+4+(l+1)%4,k+4+l) for k in (0,4) for l in range(4)],m,.075)
            ball((xx,2,6.97),(.51,.31,.51),m)
            ball((xx,1.71,6.94),.15,hot)
        bar((x,4,6),(x,4,9),.13,gold)
    if i==12:
        for j in range(3):
            y=j*2.8-3
            bar((x,y,1.85),(s*5.16,y,1.85),.58,steel)
            hoop((s*5.14,y,1.85),.52,.1,gold,2)
        tube([(x,-5,1.45),(x,1,2),(x,5,3.2)],.29,gold)
    if i==13:
        tube([(x,-4,1),(u,-1,1.42),(x,4,2,.35)],1.19,blue)
        tube([(u,-1,1.6),(u,0,3.1,.53),(u,1.5,4,.02)],.88,cyan)
        for j in range(6):
            y=j*1.68-5
            tube([(u,y,.51),(s*5,y+.77,1),(s*5,y+1.5,1.6,.03)],.54,ice if j%2 else cyan)
    if i in (14,15):
        tube([(u,-6,1.27),(u,-5,.3),(u,4,.3),(u,5,1)],.26,d)
        for j in range(7):
            y=j*1.48-4.6
            h=2.3+j*.51+sin(j*1.5)
            if i==14:
                shell('Quartz',[(u,y,.4,.54,.64),(u,y+.28,h*.7,.7,.68),(u+s*.57,y+1,h,.02,.02)],ice if j%2 else cyan,n=5,smooth=False)
            else:
                tube([(u,y,1),(u,y+.65,h*.63,.72),(u,y+.56,h*.83,.38),(u,y+1.15,h,.01)],.68,amber if j%2 else red)
                tube([(s*4.93,y,1),(s*5,y+.65,h*.65,.01)],.34,hot)
        if i==15:
            for z in (.73,2.29):ball((x,-4,z),(1,1.89,.53),charcoal)
            for j in range(4):tube([(s*4.16,-5+j*.68,2.17),(s*4.16,-5+j*.68,1.32,.03)],.24,bone)
            ball((s*4.3,-4.2,2.44),.28,hot)
    if i==16:
        tube([(x,-5,1),(u,-3,2),(x,2,2.7),(u,4,4.7),(x,3,6.92)],.74,vine)
        for j in range(4):hoop((x+s*.6,4,4+j*.35),.77,.105,gold)
        ball((x,3.6,6.36),(1.62,.72,1.94),gold)
        ball((x,3,6.37),(1.33,.54,1.66),vine)
        ball((x,2,7),(1.13,1.38,.8),lime)
        for k in (-1,1):
            ball((x+k*.65,1.09,7.22),(.31,.23,.19),black).rotation_euler.y=-k*.39
            tube([(x+k*.52,1,6.7),(x+k*.51,.9,5.89,.01)],.17,white)
        tube([(x,.98,6.46),(x,.47,6.06),(x,.02,6.05,.08)],.09,red)
    if i==17:
        for j in range(5):
            y=j*1.95-4
            tube([(x,y,.55),(u,y,1),(u,y+.55,2.42),(x,y+.77,3.16,.06)],.35,bone)
        ball((s*.83,3.15,7.16),(1.28,1.4,1.32),bone)
        ball((s*1.1,1.93,7.33),(.65,.31,.43),rubber).rotation_euler.y=-s*.34
        ball((s*.55,.42,6.95),(.19,.18,.29),wood)
        for j in range(3):tube([(s*(.33+j*.39),.97,6.59),(s*(.33+j*.39),.97,5.89,.02)],.17,bone)
    if i==18:
        for y in range(-4,5,2):
            for k in range(3):
                z=1+k*.43
                block((u,y+.14*k,z),(.53,1.96,.6),red if k!=1 else black,.14).rotation_euler.y=s*.29
                ball((s*4.7,y+.14*k,z),.116,gold)
        tube([(0,2.6,6.3),(s*2,2.6,7),(s*3.24,2.6,8.98,.01)],.52,gold)
        for k in range(3):block((s*3,3,4.63+k*.57),(1.4,1.65,.49),black).rotation_euler.y=-s*.21
    if i==19:
        bar((x,4,1),(x,4,8),.32,red)
        bar((u,4,5),(u,4,8),.07,black)
        ball((u,4,6),( .69,.69,1),amber)
        for z in (5.13,6.87):bar((u,4,z),(u,4,z+.15),.48,black)
        tube([(x,-5,1),(u,0,2),(u,3,3),(s*5.6,4,4)],.23,wood)
        for j in range(8):
            y=j*1.2-4.8
            z=1.6+j*.25
            for k in range(5):
                t=k*pi*.4
                ball((u+.44*cos(t),y+.42*sin(t),z+.25*sin(t)),(.39,.42,.28),rose if j%2 else pink)
            ball((u,y,z+.21),.24,gold)
    if i==20:
        for y,h in [(-3,1),(3,1.6)]:
            pts=[(x,y-1,.8),(s*5,y,2)]
            for j in range(11):
                t=j*.49
                r=(1.5-j*.094)*h
                p=(s*5,y+r*sin(t),2+1.5*h-r*cos(t))
                pts.append((*p,1-j*.086))
                ball((p[0]+s*.59*(1-j*.086),p[1],p[2]),.26*(1-j*.076),mint)
            tube(pts,.71,purple)
    if i==21:
        tube([(x,4,1),(x,4,6),(u,4,7),(s*5,4,6)],.21,steel)
        bar((s*5,4,4.1),(s*5,4,5.88),.58,mint,6)
        for z in (4,5.76):bar((s*5,4,z),(s*5,4,z+.29),.76,gold,6)
        for j in range(16):hoop((u,-4.7+j*.61,1.67+.48*cos(j*.8)),.41,.103,steel,2 if j%2 else 0)
        for j in range(5):tube([(x,2*j-4,1),(u,j*2-3,2),(x,j*2-2,3,.03)],.44,mint)
    if i==22:
        for j in range(7):
            blade((x,-4+j,1),(s*(5+j*.31),j-.4,2.4+j*.85),.69,white)
            blade((x,-4+j,1),(s*(4.7+j*.2),j-1,1.9+j*.42),.44,gold)
    if i==23:
        for j in range(4):
            y=-3.92+j*2.6
            hoop((u,y,1.35),.91,.19,gold,2)
            for k in range(10):
                t=k*pi/5
                block((u,y+1.13*sin(t),1.35+1.13*cos(t)),(.43,.32,.38),gold,.04).rotation_euler.x=-t
                if k%2:bar((u,y,1.35),(u,y+.89*sin(t),1.35+.89*cos(t)),.09,gold)
            ball((u,y,1.35),.39,cyan)
        for z in (4,7.32):bar((x,4,z),(x,4,z+.3),1,gold)
        shell('Sand',[(x,4,4.28,.8,.8),(x,4,5.82,.13,.13),(x,4,7.33,.8,.8)],hot)
    if i==24:
        for j in range(7):
            y=j*1.6-5
            z=1.8+j*.51
            shell('Obsidian',[(x,y,1,.06,.06),(u,y,z,.89,.8),(u+s*.48,y+.69,z+1+j*.28,.018,.018)],space if j%2 else charcoal,n=5,smooth=False)
            hoop((u,y,z),.8,.07,gold)
def crest(i,a,d,g):
    if i==17:ball((0,1.59,6.87),(1.58,1.37,.63),bone)
    if i==18:
        ball((0,3.4,6.83),(2.81,1.45,1.29),black)
        ball((0,2,6.7),.49,gold)
    if i==19:
        for z,m in ((7,red),(8,red),(8.45,black)):
            tube([(-5,4,z+.52),(-3,4,z),(3,4,z),(5,4,z+.52)],.31,m)
    if i==20:
        for j in range(-4,5):blade((0,4,5),(j*.81,4,8.58-.13*j*j),.64,rose)
        ball((0,3,6.72),1.19,white)
    if i==21:
        ball((0,3.6,6.92),(1.86,1.02,1.85),vine)
        ball((0,2.91,6.91),(1.54,.78,1.41),rubber)
        for s in (-1,1):ball((s*.57,2.18,6.94),(.45,.15,.18),mint).rotation_euler.y=-s*.39
    if i==22:
        hoop((0,3,7.35),2.1,.22,gold)
        hoop((0,3,7.35),1.79,.08,hot)
    if i==23:
        bar((0,3,7.3),(0,4,7.3),1.94,white)
        hoop((0,3,7.3),1.94,.23,gold,1)
        for j in range(12):
            t=j*pi/6
            block((1.55*sin(t),2.92,7.3+1.55*cos(t)),(.14,.15,.33),navy).rotation_euler.y=t
        for x in (-1,1):bar((0,2.77,7.3),(x,2.77,8+x*.25),.103,black)
    if i==24:
        ball((0,4,7.1),1.84,rubber)
        hoop((0,4,7.1),1.94,.18,amber,1)
        hoop((0,4,7.1),2.22,.08,gold,1)
        hoop((0,4,7.1),3.18,.084,indigo).rotation_euler.y=-.43
        for j in range(18):
            t=j*pi/9
            tube([(2*sin(t),4,7.1+2*cos(t)),(2.74*sin(t+.11),4,7.1+2.74*cos(t+.11),.01)],.19,gold)
    if i==12:
        bar((0,4,5),(0,4,9.1),.16,wood)
        prism('Pennant',[(0,9.1),(3,8.82),(2,8.22),(3,7.71),(0,7.9)],3.86,4.1,red,.06)
        hoop((0,3,6.6),1.29,.19,gold,1)
        for k in range(8):
            t=k*pi/4
            bar((0,3,6.6),(1.74*cos(t),3,6.6+1.74*sin(t)),.12,wood)
        ball((0,3,6.6),.4,gold)
    if i==13:
        for s in (-1,1):blade((0,4,5),(s*2.8,4,8.28),.73,blue)
    if i==11:
        bar((0,4,9),(0,4,10.38),.09,gold)
        prism('Flag',[(0,10.36),(1.93,9.83),(0,9.39)],3.94,4.06,red,.035)
    if i==2:
        for x in (-1,0,1):ball((x,3,6.3),.42,hot)
    if i==5:
        hoop((0,4,5.1),2.7,.24,purple,1)
        hoop((0,3.81,5.1),2.7,.098,pink,1)
    if i==6:
        points=[(-3,4,8),(-.3,4,8.48),(-.94,4,7.49),(3,4,8)]
        for p,q in zip(points,points[1:]):bar(p,q,.14,cyan)

detailed='--detail' in sys.argv
if detailed:
    exec(Path(__file__).with_name('treadmill_details.py').read_text())
angle=.51
pitch=18
font=b.data.fonts.load('C:/Windows/Fonts/ARLRDBD.TTF')
for j in range(8):
    i=(page-1)*8+j+1
    title=f'{i:02}  {names[i-1]}'
    print(title,flush=True)
    coll=collection(title)
    X=(j%4-1.5)*17
    Y=(.5-j//4)*pitch/sin(angle)
    root=empty(title,(X,Y,0))
    root.rotation_euler.z=-.55
    build(i)
    if detailed:
        detail(i)
        assert len(coll.objects)>110
    data=b.data.curves.new('Caption','FONT')
    data.font=font
    data.body=title
    data.align_x='CENTER'
    data.size=1.34
    label=put(b.data.objects.new('Caption',data),'Caption',(X,Y-11.4,.1),navy)
    label.rotation_euler.x=pi/2-angle
    label.visible_shadow=False
    b.context.view_layer.update()
    obj=put(b.data.objects.new('ID',b.data.meshes.new_from_object(label.evaluated_get(b.context.evaluated_depsgraph_get()))),'ID',label.location)
    obj.rotation_euler=label.rotation_euler
    obj.visible_shadow=False
    b.data.objects.remove(label,do_unlink=True)
coll=collection('Studio')
root=None
block((0,0,-.24),(240,220,.27),paint('Backdrop','fafaff',0,.8))
cam=put(b.data.objects.new('Camera',b.data.cameras.new('Sheet')),'Camera',(0,-100*cos(angle),3+100*sin(angle)))
scene.camera=cam
cam.rotation_euler.x=pi/2-angle
cam.data.type='ORTHO'
cam.data.ortho_scale=68
for y in (-19,19):
    for x,dy,h,p in [(-17,-14,27,12800),(23,-8,20,8000),(0,14,22,12000)]:
        l=b.data.lights.new('Softbox','AREA')
        l.energy=p*.48
        l.size=22
        light=put(b.data.objects.new('Light',l),'Light',(x,y+dy,h))
        light.rotation_euler=Vector((-x,-dy,-h)).to_track_quat('-Z','Y').to_euler()
scene.world=b.data.worlds.new('Sky')
scene.world.color=(.34,.38,.47)
scene.render.engine='CYCLES'
scene.cycles.samples=8
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.view_settings.look='AgX - High Contrast'
scene.render.resolution_x=2040
scene.render.resolution_y=1080
name=f'Treadmills{page}'
if detailed:
    name+='Detail'
    scene.render.resolution_x=2448
    scene.render.resolution_y=1296
    scene.render.threads_mode='FIXED'
    scene.render.threads=10
scene.render.filepath='//'+name+'.png'
b.context.preferences.filepaths.save_version=0
b.ops.object.select_all(action='DESELECT')
for screen in b.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_perspective='CAMERA'
            area.spaces.active.overlay.show_overlays=False
            area.spaces.active.shading.color_type='MATERIAL'
path=str(out/(name+'.blend'))
b.ops.wm.save_as_mainfile(filepath=path,compress=True)
b.ops.wm.open_mainfile(filepath=path)
assert len(b.context.scene.collection.children)==9
assert all(len(c.objects)>30 for c in b.data.collections if c.name!='Studio')
b.ops.render.render(write_still=True)
