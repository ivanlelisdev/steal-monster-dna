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
    dark=''.join('%02x'%int(int(b[j:j+2],16)*.57) for j in (0,2,4))
    kind={36:2,37:22,38:14,39:17,40:5}.get(i,i)
    heavy=kind in (5,11,17,23,29,35)
    quad=heavy or kind in (1,6,7,8,13,14,20)
    flying=kind in (4,10,16,22,28,34)
    floating=kind in (3,9,15,21,25,26,27)
    big=kind in (2,31,32,33)
    y,z=(2.55,-1.45) if quad else (3.25,-.55)
    box('Body',b,0,1.65 if quad else 1.95,0,3.15 if heavy else 2.35,2.1,3.2 if quad else 1.95)
    box('Body',cream,0,1.9,-.97,1.65,1.55,.24)
    box('Head',b,0,y,z,3.14,2.25,2.2)
    box('Head',dark,0,y-.16,z-1.1,2.9,1.13,.18)
    bird=kind in (4,10,16)
    box('Head',a if bird else cream,0,y-.58,z-1.27,.8 if bird else 1.45,.71,.58)
    if not bird:
        box('Head',ink,0,y-.39,z-1.58,.6,.3,.15)
    for s in (-1,1):
        limb='Left' if s<0 else 'Right'
        box('Head',snow,.91*s,y+.04,z-1.19,.73,.93,.18)
        box('Head',ink,.85*s,y+.02,z-1.27,.49,.74,.18)
        box('Head',snow,.85*s-.08,y+.23,z-1.38,.16,.18,.08)
        box('Head',dark if not big else a,s*.92,y+.57,z-1.25,.98,.21,.28,s*(18 if big or kind%6==0 else 6))
        if not bird: box('Head',snow,s*.55,y-.94,z-1.46,.2,.43,.21)
        for k in (0,1): box('Head',b,s*.77,y+1.15,z-.56+k*.93,.44,.17,.44)
        if not floating:
            for p in ([-1,1] if quad else [0]):
                box(limb,b,s*.84,.65,p,1.05,1.19,1.07)
                box(limb,dark,s*.84,.31,p-.14,1.14,.62,1.33)
                for k in (-1,1): box(limb,cream,s*.84+k*.24,.22,p-.84,.24,.36,.26)
        if not quad:
            box(limb,b,s*1.64,2,0,1.35 if big else .85,1.8 if big else 1,.98,13*s)
            box(limb,dark,s*1.84,1.2 if big else 1.6,-.25,1.46 if big else .9,1,1.35)
        if flying or i in (38,39,40):
            for k in range(3):
                box('Wing'+limb,a if k==0 else dark,s*(2.75-k*.51),3.01-k*.57,.6,2.27,.65,.52,s*29)
        if heavy or kind in (18,21,22,28,32,33,34):
            box('Head',a,s*1.52,y+.93,z,.76,.68,.72,31*s)
            box('Head',cream,s*1.85,y+1.45,z,.45,1,.51,-18*s)
        elif not floating:
            box('Head',dark,s*1.34,y+(.35 if big else 1.18),z,.94,1.32 if kind in (7,14) else .88,.59,-s*24)
            box('Head',a,s*1.34,y+(.35 if big else 1.18),z-.31,.53,.59,.12,-s*24)
        if kind==17: box('Head',snow,s*1.22,y-1,z-1.45,.47,1.53,.48,-s*15,-25)
        if kind in (8,20):
            box(limb,dark,s*2,1.35,-1.52,1.13,1.17,1.22)
            for k in (-1,1): box(limb,a,s*2,1.35+k*.39,-2.23,.86,.3,.78)
        if kind in (6,12,16,24,30,33):
            for k in range(3): box('Head',a,s*1.63,y+1-k*.77,z+.24,.82,.96,1.6,s*(1-k)*34)
        if kind in (31,32,33,35):
            box(limb,dark,s*1.97,2.83,.07,1.76,.9,1.72,-16*s)
            box(limb,a,s*2.22,2.94,-.81,.94,.34,.21,-16*s)
            for k in (-1,0,1):
                box(limb,cream,s*1.9+k*.35,.93,-.99,.25,.5,.42)
        if kind in (22,34):
            box('Wing'+limb,a,s*3.4,3.27,.73,1.6,1.71,.39,24*s)
            box('Wing'+limb,dark,s*3.82,3.58,.43,.44,2.75,.53,-29*s)
            box('Wing'+limb,cream,s*4.54,4.82,.43,.39,.64,.36,-29*s)
        if kind in (9,25,35):
            box('Head',a,s*1.28,y+1.47,z,.17,.92,.17,-28*s)
            box('Head',a,s*1.52,y+1.97,z,.54,.54,.54,29*s)
        if kind in (1,5):
            box('Head',a,s*1.39,y+1.36,z,.47,1.64,.65,-52*s)
        if kind in (11,12,32):
            for k in range(4): box('Head',a if k%2 else dark,s*1.72,y+.69-k*.48,z-.65,.62,.49,.65)
        if i in (26,28,37):
            box('Head',a,s*1.91,y,z,.54,1.43,.43,-50*s)
        if kind in (29,35):
            box('Head',dark,s*1.54,y-.39,z-.67,.58,.94,1.15)
            for k in (-1,1): box('Head',a,s*1.59,y-.38+k*.17,z-1.28,.4,.14,.16)
    if kind in (12,32):
        box('Head',a,0,y+.96,z-1.16,3.54,.33,.34)
        box('Head','39fff3',0,y+.96,z-1.37,.54,.54,.24,45)
    if kind in (31,34,35,26):
        box('Head',ink,0,y-.86,z-1.59,1.96,.65,.16)
        for x in (-.81,-.42,.42,.81): box('Head',snow,x,y-.74,z-1.72,.23,.43,.17)
    if kind==17: box('Head',b,0,y-1.1,z-1.68,.76,1.98,.69)
    if kind in (8,20) or i==36:
        for k in range(4): box('Tail',dark,0,1.72+k*.96,2.2,.79,1.35,.81)
        box('Tail',a,0,5,1.67,.8,.78,1.6,0,28)
    elif quad or kind%6==0:
        box('Tail',b,0,2,1.89,.87,.9,1.87,0,-31)
        box('Tail',a,0,2.53,2.69,.78,.87,.91)
    if kind in (3,27):
        box('Head',a,0,y+1.24,z,4,.53,3)
        box('Head',a,0,y+1.63,z,2.93,.67,2.3)
        for x in (-1,0,1): box('Head',snow,x,y+1.34,z-1.52,.38,.35,.13)
    elif kind in (26,29) or i==37: box('Head',a,0,y+1.34,z-.53,.51,1.46,1,0,-25)
    else:
        for k in (-1,0,1): box('Head',a,.48*k,y+1.25,z,.43,1.12-.4*abs(k),.67,-k*29)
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
    parent.location=((2.5-i%6)*9,0,(3-i//6)*8)
    for group,color,x,y,z,w,h,d,roll,pitch in parts:
        if color not in palette:
            mat=bpy.data.materials.new(color)
            mat.diffuse_color=[(int(color[j:j+2],16)/255)**2.2 for j in (0,2,4)]+[1]
            palette[color]=mat
        mesh=bpy.data.meshes.new(group)
        bm=bmesh.new()
        bmesh.ops.create_cube(bm,size=1)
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
scene.camera.location=(11,65,12)
scene.camera.rotation_euler=(Vector((0,0,-1.5))-scene.camera.location).to_track_quat('-Z','Y').to_euler()
cam.type='ORTHO'
cam.ortho_scale=67
for pos,power in [((30,40,55),4),((-15,45,10),2),((-35,-25,35),3)]:
    light=bpy.data.lights.new('Key','SUN')
    light.energy=power
    light.angle=.4
    ob=bpy.data.objects.new('Key',light)
    scene.collection.objects.link(ob)
    ob.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES'
scene.cycles.samples=4
scene.render.resolution_x=1440
scene.render.resolution_y=1720
scene.render.filepath=str(root/'Preview.png')
bpy.ops.render.render(write_still=True)
