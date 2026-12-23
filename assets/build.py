"""Generate portable part recipes and an editable Blender roster. Run from repo root."""
from pathlib import Path
import json
from math import radians
root = Path(__file__).resolve().parent
names = "Spriglet,Moss Kong,Clovercap,Skybeak,Bramblehorn,Sunmane,Dune Pup,Sandpinch,Cactuskip,Emberwing,Relic Ram,Pharaoh Rex,Snowcub,Glacier Wolf,Flurry Puff,Aurora Owl,Tuskberg,Icefang,Ashling,Coalclaw,Cinder Imp,Pyro Drake,Basalt Bull,Blaze Rex,Oozelet,Toxin Shark,Spore Orb,Neon Bat,Scrap Rhino,Gamma Rex,Giant Gorilla,Sand Colossus,Frost Titan,Magma Dragon,Toxic Behemoth,Venom Kong,Abyss Drake,Skyfang,Frostwing,Thornclaw,Topiary,Saguaro,Shard,Fumarole,Glowcap,Canister".split(',')
skins = """70d436 39835e c6f257 199ee5 166e65 f4a31b db8c41 b94a30 82b437 fd5136 c99453 1f6880
83cefd 5484bd f3cfea 7663d6 547799 273a98 d65338 473144 ee8925 c62249 3c3349 9e2754
7be437 306a88 e047ba 563dae 697694 3d227e 533957 c58043 388dcc 911f39 572483 4b3276 2359a5 6389b7 4878a5 236d5b""".split()
accents = """ffe539 89ff64 fe5f86 ffd035 bdfd28 ff5724 ffe674 ffad21 f9466a ffd32b 76ffff ffd246
ffffff 60ffff 8dedff 5effda a7efff a079ff ffb022 f23e19 ffdf46 f98217 ee4e19 fda130
36f5cb 9bf317 82ff52 ff48bd 55ef21 a6ff24 89ff55 34f1da c0ffff ff831d 95ff22 90fd22 20ffce fbdf49 62fafa ff5321""".split()
ink, snow, cream = '201a39','fffcf1','ffdea3'
def design(i):
    parts=[]
    def box(group,color,x,y,z,w,h,d,roll=0,pitch=0):
        parts.append([group,color,x,y,z,w,h,d,roll,pitch])
    if i>40:
        c=['5add5e','47c284','6adfff','4d3954','c137ad','34dadc'][i-41]
        box('Base','884456' if i==41 else c,0,2,0,1.3,4,1.3)
        if i==41:
            for j in range(3): box('Leaves',['309b60',c,'a5f455'][j],0,3+j,0,4-j,1.6,4-j)
        if i==42:
            for s in (-1,1):
                box('Stem',c,s,2+s*.4,0,1,.7,.7)
                box('Stem',c,s*1.4,2.5+s*.4,0,.65,1.6,.7)
                box('Bud','ff5f89',s*1.4,3.35+s*.4,0,.5,.4,.5)
        if i==43:
            for s in (-1,0,1): box('Spike',snow if s==0 else c,s,2,0,.95,5-abs(s)*2,.95,-25*s)
        if i==44:
            for j in range(5): box('Ring',c if j%2==0 else 'ff5724',0,j*.8+.4,0,4-j*.45,.82,4-j*.45)
            box('Lava','ffc72a',0,4,0,1.6,.3,1.6)
        if i==45:
            box('Cap','9eff18',0,3,0,4,.5,4)
            box('Cap',c,0,3.65,0,4.3,1,4.3)
            box('Cap',c,0,4.4,0,3,.65,3)
            for s in (-1,1): box('Spot',snow,s,3.7,-2.15,.65,.6,.1)
        if i==46:
            for j in (.25,3.9):
                box('Seal',ink,0,j,0,2,.5,2)
                box('Seal',snow,0,j+.3,0,1.9,.15,1.9)
            box('Cross',snow,0,2,-.7,.3,1,.15)
            box('Cross',snow,0,2,-.7,1,.3,.15)
        return parts
    b,a=skins[i-1],accents[i-1]
    b,a={
        1:('ffab91','79ce27'),2:('674337','8fc931'),3:('87d630','bce82d'),
        4:('284aa4','fb4351'),5:('864932','80ba28'),6:('ffb529','ff6814'),
        7:('f6b961','ca432c'),8:('85402c','ffab25'),9:('89bb36','ff638e'),
        10:('403044','ff931e'),11:('cd9e68','3bbfc2'),12:('efa53b','264998'),
        13:('dceaff','52b6ef'),14:('8bcaff','effaff'),15:('eef1ff','8bbcff'),
        16:('404c98','21e7cf'),17:('81432f','dceaff'),18:('c4e6ff','2660c1'),
        19:('583645','ff7411'),20:('77373a','ff870c'),21:('c23244','ffae1f'),
        22:('a92342','ff9826'),24:('812445','ff8320'),26:('7636a2','a8e936'),
        27:('9130d9','a4f421'),29:('75727c','ffb229'),30:('504067','9bf420'),
        31:('623190','a0da1e'),33:('90caff','f3faff'),36:('54372e','92cd21'),
        37:('643299','9fe522'),38:('97b7ed','305ec2'),39:('753b29','e22e27'),
        40:('795039','b92e59')}.get(i,(b,a))
    dark=''.join('%02x'%int(int(b[j:j+2],16)*.57) for j in (0,2,4))
    H,B,T='Head','Body','Tail'
    def oval(*args):
        box(*args)
        parts[-1].append('Ball')
    def spike(g,c,x,y,z,w,h,d,r=0,p=0):
        box(g,c,x,y,z,w,h,d,r,p)
        parts[-1].append('Wedge')
    def stud(g,c,x,y,z):
        box(g,c,x,y,z,.14,.25,.25,90)
        parts[-1].append('Cylinder')
    ape=i in (2,31,32,33,36)
    rex=i in (12,24,30)
    dragon=i in (22,34,37)
    bird=i in (4,16)
    wings=bird or dragon or i in (10,15,28,38,39)
    bug=i in (8,10,20,35)
    floaty=i in (4,10,15,16,21,25,26,27,28)
    mammoth=i in (17,39)
    heavy=mammoth or i in (11,23,29,35)
    low=i in (1,3,8,10,13,19,20,25,26,27,35)
    quad=not (ape or rex or floaty)
    y=3.56 if ape else 3.15 if rex or dragon or wings and not quad else 1.63 if low else 2.65
    z=-1.02 if ape else -1.66 if quad or rex or i==26 else -.6
    width=2.9 if ape or heavy else 1.85 if quad else 2.2
    cy=2.38 if ape or floaty else 1.32 if low else 1.86
    # Paired chest and rump profiles give the spine a taper.
    oval(B,dark,0,cy-.21,.58,width*.86,1.72,2.45 if quad else 1.8)
    oval(B,b,0,cy,-.23,width,2.55 if ape or heavy else 1.94,2.5)
    oval(B,cream if i in (1,3,4,7,9,12,22,31,34) else a,0,cy-.19,-.89,width*.65,1.62,1.22)
    if quad or rex:
        oval(B,b,0,y-.55,z+.52,width*.78,1.94,1.66,0,22)
    if i in (1,2,5,9,14,17,19,23,24,29,30,34,38,39,40):
        for j in range(3):
            c='ab6740' if i==1 else 'e6efff' if mammoth else 'db47ff' if i==30 else a
            x=.46*(j-1)
            h=cy+(.95 if heavy else .81)
            if i in (19,23,24,30,34):
                spike(B,c,0,h+.25,.12+j*.57,.54,1.43-j*.18,.77,0,26)
            else:
                box(B,c,x,h,.65,.65,.42,1.28,-22*(j-1),12)
                stud(B,c,x,h+.24,.65)
    radius=1.37 if ape or heavy or floaty or low else 1.08
    if i==30: radius=.82
    if i==34:
        for j in range(3): spike(B,'ff640d',0,3.03,.66+j*.53,.68,2-j*.37,.89,0,26)
    for side in ((-1,1) if i==30 else (0,)):
        g='Twin' if side==1 else H
        x=side*.91
        oval(g,b,x,y,z,radius*2.14,2*radius,1.97)
        snout=rex or dragon or i in (6,7,14,18,23,26,29,35,38)
        mouth=snout or ape or i in (21,28)
        muzzle=cream if i in (1,2,5,6,7,9,11,13,14,18,31,36,38,40) else a if i in (26,35,37) else b
        if bird:
            spike(g,'ffb42a',x,y-.27,z-1,.5,.53,.88,0,30)
        elif mouth:
            d=1.48 if snout else .83
            oval(g,ink,x,y-.39,z-1,radius*1.25,.96,d)
            oval(g,muzzle,x,y-.04,z-1.1,radius*1.38,.57,d)
            oval(g,muzzle,x,y-.81,z-.99,radius*1.26,.36,d)
            oval(g,'fa596d',x,y-.63,z-1.11,radius*.73,.19,d*.98)
            if not rex and not dragon:
                oval(g,ink,x,y+.04,z-1.1-d*.48,.54,.29,.23)
            for s in (-1,1):
                spike(g,snow,x+s*radius*.41,y-.39,z-1-d*.39,.23,.9 if i==18 else .44,.24,180,0)
        elif i not in (25,27):
            oval(g,muzzle,x,y-.4,z-.87,1.19,.83,.79)
            oval(g,'f47b83' if i==1 else ink,x,y-.29,z-1.25,.66,.46,.23)
        for s in (-1,1):
            ex=x+s*radius*.51
            if i!=25:
                oval(g,ink,ex,y+.25,z-.84,.59,.68,.34)
                oval(g,a if i in (10,19,20,24,27,29,30,32,35) else snow,ex,y+.28,z-.99,.42,.48,.12)
                oval(g,ink,ex-s*.035,y+.25,z-1.04,.28,.41,.1)
                oval(g,snow,ex-.066,y+.37,z-1.09,.117,.13,.066)
            if ape or rex or dragon or i in (6,14,16,18,20,21,23,28,29,35,38):
                box(g,dark if i!=33 else snow,ex,y+.56,z-.93,radius*.79,.23,.38,s*24)
            if i in (1,5,6,7,9,11,13,14,17,18,28,38,39,40):
                size=2.1 if i in (7,9,28) else 1.1
                oval(g,b,x+s*radius*.87,y+size*.54,z,.89,size,.64,-s*31)
                oval(g,'ff958a' if i in (1,7,9) else dark,x+s*radius*.87,y+size*.54,z-.22,.52,size*.75,.31,-s*31)
            if i in (5,40):
                for j in range(3):
                    box(g,dark,s*(1+j*.53),y+1+j*.5,z,.36,1.05,.42,s*(51 if j==2 else -47))
                    spike(g,a,s*(1.25+j*.54),y+1.43+j*.49,z-.12,.4,.74,.39,-s*18)
            if i in (6,12,14,16,24,33,34,38):
                for j in range(4):
                    spike(g,a if j%2==0 else b,s*(radius+.04),y+1.05-j*.57,z+.26,.89,1.51,1.29,s*(j*38-139),16)
            if mammoth:
                for j in range(3):
                    oval(g,cream,s*(1+.16*j),y-1.1+.17*j*j,z-1.05-.62*j,.48-j*.07,.53,1,0,j*27)
                spike(g,'edf4ff',s*.56,y+.86,z-.72,1.07,1.56,.89,180+s*22)
            if i in (11,21,22,23,32,34,37):
                for j in range(3):
                    box(g,cream if dragon else a,s*(1.1+.46*(j>0)),y+.55+j*.48,z+.14*j,.68-j*.13,.83,.73,s*(j*42-64))
    if mammoth:
        oval(H,b,0,y-1,z-1.17,.81,2.36,.81,0,13)
        oval(H,dark,0,y-2,z-1.56,.78,.73,.96)
    if ape or i in (1,6,12,21,28):
        for j in range(-2,3):
            c=a
            oval(H,c,j*.39,y+radius-.05-.1*abs(j),z+.26,.57,1.42,.75,-j*26,32)
    if i==32:
        for j in range(-4,5):
            from math import sin,cos
            box(B,'ffb52e',2*sin(j*.37),3.48+2*cos(j*.37),.24,.66,1.1,.46,-j*21)
    if i in (3,27):
        for j in range(-2,3):
            oval(H,'af3ce8' if i==27 else '73bc20',j*.77,y+1.26-.12*j*j,z,1.44,1.15,2.48,-j*18)
            if i==27: stud(H,a,j*.78,y+1.86-.12*j*j,z)
    if i in (26,29,37):
        spike(H,cream if i==29 else a,0,y+.97,z-(1.31 if i==29 else 0),.62,1.64,1.19,0,-18)
    if i==9:
        for j in (-1,0,1): oval(B,a,j*.36,3.19,1,.62,.86,.78,-48*j)
    for s,limb in ((-1,'Left'),(1,'Right')):
        if not floaty and not bug:
            for rear in ([False,True] if quad else [False]):
                g='Rear'+limb if rear else limb
                x=s*width*.37
                p=1.04 if rear else -.83 if quad else .28
                h=cy-.24
                oval(g,b,x,h,p,.93 if not heavy else 1.33,h*1.27,1.11,-s*17)
                box(g,dark,x*1.18,h*.45,p,.64,h*.84,.78,0,-13 if rear else 11)
                oval(g,dark if not mammoth else b,x*1.18,.35,p-.19,1.01,.74,1.26)
                for k in (-1,1):
                    spike(g,cream,x*1.18+k*.21,.2,p-.79,.32,.41,.59)
        if ape:
            g='Arm'+limb
            oval(g,b,1.72*s,2.84,-.15,1.97,1.98,1.87,-s*24)
            box(g,b,1.97*s,2.26,-.5,1.28,2.05,1.28,s*25,23)
            for j in (-1,1): stud(g,b,1.69*s+j*.27,3.81,-.17)
            for j in (-1,1): box(g,a,s*2.39+j*.29,1.79,-2.043,.29,.28,.17,19*s,25)
            oval(g,a,2.39*s,1.56,-1.12,1.93,1.53,1.97,19*s,25)
            for j in range(-1,2):
                box(g,dark,2.52*s+j*.48,.6,-1.69,.5,1.18,1.22,-j*8,9)
                box(g,b,2.52*s+j*.48,.8,-2.23,.45,.59,.28)
            oval(g,b,1.74*s,.87,-1.88,.76,1.02,.93,s*21)
            if i==33:
                for j in (-1,0,1):
                    spike(g,'48dfff',s*(1.95+.38*j),3.71,-.35,.52,2.18-.56*abs(j),.68,-s*(27+23*j))
        if rex or i==21:
            oval('Arm'+limb,b,s*1.21,1.97,-1.04,.62,1.39,.68,s*21,36)
            spike('Arm'+limb,cream,s*1.44,1.39,-1.5,.46,.65,.58,180)
        if bug:
            for j in range(3):
                g=limb if j%2 else 'Rear'+limb
                box(g,dark,s*1.51,1.41,j-1,.53,1.74,.53,-s*63)
                spike(g,b,s*2.34,.92,j-1,.54,1.91,.64,180+s*19)
            if i in (8,20):
                oval(limb,b,2.25*s,1.33,-2.13,1.57,1.64,1.57)
                for k in (-1,1):
                    spike(limb,a,2.25*s,1.33+k*.42,-2.93,1,.75,1.38,90+k*90,15*k)
        if i in (29,35):
            box(B,dark,1.22*s,2.33,.42,.98,1.64,2.29,13*s)
            for j in range(3): box(B,a,1.73*s,2.34,j*.58-.21,.12,.94,.28,0,26)
        if i==35:
            for j in range(3):
                box(B,a if j==1 else ink,s*.81,2.57+j*.94,.67,1.56 if j==1 else .36,1.38,1.38,90)
                parts[-1].append('Cylinder')
            box(B,ink,s*1.36,2.76,.71,.33,1.57,.52,-s*43)
            oval(H,a,s*.92,1.07,z-1.25,.18,.81,.19)
        if i==25:
            box(H,b,s*.77,3.05,z,.19,1.74,.22,-s*23)
            oval(H,a,s*1.07,3.86,z,.91,.91,.91)
            oval(H,ink,s*1.07,3.86,z-.32,.64,.64,.39)
            oval(H,snow,s*1.16,3.99,z-.51,.16,.16,.12)
            oval(B,b,s*.97,.68,0,1.73,.83,2.53)
        if i==27:
            for j in range(3): oval('Arm'+limb,b,s*(j*.52+.27),1.05,z,.39,1.65,.42,26*s*(-1)**j)
        if wings:
            g='Wing'+limb
            feather=bird or i in (15,38)
            box(g,dark,1.81*s,3.11,.44,2.22,.38,.51,39*s)
            for j in range(0 if i in (22,34,39) else 5):
                c=[b,a,snow,b,a][j] if feather else a
                spike(g,c,s*(3.07-.27*j),3.91-.51*j,.51,.84 if feather else 1.29,2.45-j*.17,.39,-s*(48+j*11))
                if not feather: box(g,dark,s*(3.13-.27*j),4.23-.51*j,.29,.16,2.31-.17*j,.21,-s*(48+j*11))
            if i in (22,34,39):
                for j in range(4):
                    x=1.52+j*.87
                    ywing=3.65-abs(j-1)*.54
                    box(g,'ff6421' if i==34 else a,x*s,ywing,.65,1.16,2.32-j*.15,.26,-s*(19-j*11))
                    box(g,dark,x*s,ywing+1.04-j*.08,.37,1.34,.32,.34,s*(33 if j==0 else -31))
                    box(g,b,x*s,ywing,.41,.16,2.37-j*.15,.22,s*(19-j*13))
                    spike(g,b,x*s,ywing-.98,.42,.68,1.32,.35,180-s*24)
            if not feather: spike(g,cream,2.59*s,4.99 if i in (22,34,39) else 4.21,.38,.38,.81,.49,-s*21)
        if i in (26,37):
            spike(B,b,s*1.52,cy-.16,0,.82,2.13,1.13,-s*113)
            for j in range(3): spike(H,snow,s*(.1+.22*j),y-.37,z-1.69,.14,.31,.2,180)
        if i in (2,31,33,36):
            for j in range(3):
                spike(H,snow if i==33 else dark,s*(.46+.31*j),y-.95+.27*j,z-.87,.48,1.26,.57,180+s*17)
            box('Arm'+limb,b,1.81*s,3.46,-.17,1.49,.68,1.67,-s*15)
        if i in (12,24):
            for j in range(4):
                box(H,a if j%2==0 else b,s*radius,y+.76-j*.32,z,.56,.33,1.18,-s*10)
        if i in (5,40):
            oval(B,'6db934',s*.74,2.36,-.88,.69,1.24,.49,-s*38)
            if i==40:
                for j in range(3): spike(limb,a,s*.82+(j-1)*.27,.36,-1.51,.26,.72,.88,180,-30)
        if i in (6,14,18,23,34):
            for j in range(3): oval(H,a,s*(.39+.42*j),y+1.22-.18*j,z,.61,1.54,.74,-s*(21+21*j),29)
    if i in (8,36):
        for j,(h,p,r) in enumerate([(1.7,1.69,37),(2.58,2.33,18),(3.61,2.44,-7),(4.62,2.12,-34),(5.34,1.38,-62)]):
            oval(T,'cc7530' if j%2 else 'ffb62c',.48*j,h,p,1.18,1.52,1.24,-21,r)
        spike(T,'ff9c1a',2.44,5.1,.69,.73,1.35,.82,149,24)
    elif not ape and i not in (3,13,15,16,20,25,27,35):
        for j in range(3):
            oval(T,b if j<2 else a,.25*j,cy+.27*j,1.48+j*.82,1.03-j*.19,.89-j*.14,1.62,0,18)
        if i in (4,26,37):
            for s in (-1,1): spike(T,a,.52,cy+.56+s*.58,3.63,.38,1.71,.89,90-s*90,27*s)
    return parts

designs=[design(i) for i in range(1,47)]
assert len(names)==len(designs) and all(min(p[5:8])>0 for parts in designs for p in parts)
(root.parent/'shared'/'Parts.luau').write_text('-- Generated by assets/build.py\nreturn {\n'+''.join(
    json.dumps(parts,separators=(',',':')).replace('[','{').replace(']','}')+', -- '+name+'\n'
    for parts,name in zip(designs,names))+'}\n')

import bpy, bmesh
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.world=bpy.data.worlds.new('Deep blue')
scene.world.color=(.05,.08,.16)
palette={}
for i,(name,parts) in enumerate(zip(names,designs)):
    parent=bpy.data.objects.new(name,None)
    scene.collection.objects.link(parent)
    parent.location=((2.5-i%6)*10,0,(3-i//6)*8)
    for group,color,x,y,z,w,h,d,roll,pitch,*shape in parts:
        if color not in palette:
            mat=bpy.data.materials.new(color)
            mat.diffuse_color=[(int(color[j:j+2],16)/255)**2.2 for j in (0,2,4)]+[1]
            palette[color]=mat
        mesh=bpy.data.meshes.new(group)
        bm=bmesh.new()
        if shape==['Ball']:
            bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.5)
        elif shape==['Cylinder']:
            from mathutils import Matrix
            bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=.5,radius2=.5,depth=1,matrix=Matrix.Rotation(radians(90),4,'Y'))
        else:
            bmesh.ops.create_cube(bm,size=1)
            if shape==['Wedge']:
                for v in bm.verts:
                    if v.co.z>0: v.co.y=-.5
                bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.001)
        for v in bm.verts:
            v.co.x*=w
            v.co.y*=d
            v.co.z*=h
        bm.to_mesh(mesh)
        bm.free()
        ob=bpy.data.objects.new(group,mesh)
        scene.collection.objects.link(ob)
        ob.parent=parent
        ob.location=(x,-z,y)
        ob.rotation_euler=(radians(pitch),-radians(roll),0)
        ob.data.materials.append(palette[color])
        if shape==['Ball']: continue
        mod=ob.modifiers.new('Soft toy edge','BEVEL')
        mod.width=min(.085,min(w,h,d)*.18)
        mod.segments=2
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'Roster.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'Roster.glb'),export_apply=True)
assert (root/'Roster.glb').read_bytes()[:4]==b'glTF'
cam=bpy.data.cameras.new('Roster')
scene.camera=bpy.data.objects.new('Roster camera',cam)
scene.collection.objects.link(scene.camera)
scene.camera.location=(32,90,18)
scene.camera.rotation_euler=(Vector((0,0,-1.5))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
cam.type='ORTHO'
cam.ortho_scale=74
for pos,power in [((30,40,55),4),((-15,45,10),2),((-35,-25,35),3)]:
    light=bpy.data.lights.new('Key','SUN')
    light.energy=power
    light.angle=.4
    ob=bpy.data.objects.new('Key',light)
    scene.collection.objects.link(ob)
    ob.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'
scene.cycles.samples=3
scene.render.threads_mode='FIXED'
scene.render.threads=4
scene.render.resolution_x=1440
scene.render.resolution_y=1720
scene.render.filepath=str(root/'Preview.png')
bpy.ops.render.render(write_still=True)
