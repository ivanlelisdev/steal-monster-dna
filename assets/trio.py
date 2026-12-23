"""Run with bpy in an isolated process. Coordinates are X right, -Y forward, Z up."""
from pathlib import Path
from math import sin,cos,pi,radians
import bpy,bmesh
from mathutils import Vector
out=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
materials={}
roots=[]
def mat(c):
    if c not in materials:
        m=bpy.data.materials.new(c)
        m.use_nodes=True
        bs=m.node_tree.nodes.get("Principled BSDF")
        m.diffuse_color=(*[(int(c[j:j+2],16)/255)**2.2 for j in (0,2,4)],1)
        bs.inputs["Base Color"].default_value=m.diffuse_color
        bs.inputs["Roughness"].default_value=.19 if c in (ink,white) else .46
        materials[c]=m
    return materials[c]
def root(name,x,angle):
    global parent,groups
    groups={}
    parent=bpy.data.objects.new(name,None)
    scene.collection.objects.link(parent)
    parent.location.x=x
    parent.rotation_euler.z=radians(angle)
    roots.append(parent)
def joint(name,pos):
    global pivot
    pivot=bpy.data.objects.new(parent.name+"."+name,None)
    scene.collection.objects.link(pivot)
    pivot.parent=parent
    pivot.location=pos
    groups[name]=pivot
def mesh(name,c,v,f,center,rot=(0,0,0),bevel=0,smooth=False):
    data=bpy.data.meshes.new(name)
    data.from_pydata(v,[],f)
    bm=bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),name
    bm.to_mesh(data)
    bm.free()
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.parent=pivot
    ob.location=Vector(center)-pivot.location
    ob.rotation_euler=tuple(map(radians,rot))
    data.materials.append(mat(c))
    if bevel:
        mod=ob.modifiers.new("Edge glint","BEVEL")
        mod.width=bevel
        mod.segments=2
    for p in data.polygons:p.use_smooth=smooth
    return ob
def signed(x,e): return (1 if x>=0 else -1)*abs(x)**e
def loft(name,c,center,rows,e=.8,n=12,rot=(0,0,0),bevel=0,smooth=False):
    v=[]
    for z,w,d,x,y in rows:
        for j in range(n):
            t=2*pi*(j+.5)/n
            v.append((x+w*signed(cos(t),e),y+d*signed(sin(t),e),z))
    f=[list(range(n))[::-1],list(range(len(v)-n,len(v)))]
    for j in range(len(rows)-1):
        for k in range(n):
            a=j*n+k
            b=j*n+(k+1)%n
            f.append((a,b,b+n,a+n))
    return mesh(name,c,v,f,center,rot,bevel,smooth)
def blob(name,c,p,r,rot=(0,0,0),e=.84,gloss=False):
    w,d,h=r
    m=9 if gloss else 7
    return loft(name,c,p,[(h*signed(sin(t),e),w*cos(t)**e,d*cos(t)**e,0,0)
        for t in [(j/m-.5)*3.02 for j in range(m+1)]],e,16 if gloss else 12,rot,0,gloss)
def plate(name,c,p,r,rot=(0,0,0),bevel=.045):
    x,y,z=r
    return loft(name,c,p,[(-z,x,y,0,0),(z,x,y,0,0)],.42,8,rot,min(bevel,min(r)*.13))
def tube(name,c,pts,n=9):
    rows=[]
    path=[Vector(p[:3]) for p in pts]
    u=Vector((1,0,0))
    for j,p in enumerate(path):
        tangent=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
        if abs(tangent.dot(u))>.99:u=Vector((0,1,0))
        u=(u-tangent*tangent.dot(u)).normalized()
        v=tangent.cross(u)
        rows.extend([p+pts[j][3]*(u*cos(2*pi*k/n)+v*sin(2*pi*k/n)) for k in range(n)])
    faces=[list(range(n))[::-1],list(range(len(rows)-n,len(rows)))]
    for j in range(len(path)-1):
        for k in range(n):
            a=j*n+k
            b=j*n+(k+1)%n
            faces.append((a,b,b+n,a+n))
    mesh(name,c,rows,faces,(0,0,0))
def leaf(c,p,r,rot):
    w,d,h=r
    loft("Folded leaf",c,p,[(0,.06*w,.1*d,0,0),(.36*h,.86*w,.88*d,0,0),(.63*h,w,d,0,.18*d),(.87*h,.61*w,.53*d,0,.55*d),(h,.04*w,.05*d,0,d)],1,8,rot)
ink,white,cream="251421","fffefd","ffedc5"
lime,green,olive="b4dd34","80be1e","467319"
def eyes(x,y,z,r,tint):
    for s in (-1,1):
        p=s*x
        blob("Orbit",white,(p,y,z),(r*1.16,r*.63,r*1.13),gloss=True)
        blob("Iris",tint,(p,y-.25*r,z),(r,r*.64,r),gloss=True)
        blob("Pupil",ink,(p+.035,y-.54*r,z+.03),(r*.82,r*.43,r*.85),gloss=True)
        for dx,dz,k in [(-.26,.41,.25),(.53,-.22,.1)]:
            blob("Catchlight",white,(p+r*dx,y-r*.95,z+r*dz),(r*k,r*k*.46,r*k),gloss=True)
def stud(c,p,s,rot=(0,0,0)):
    plate("Raised stud",c,p,(s,.043,s),rot,.024)

# Acorn piglet
root("Spriglet",-4.65,-32)
pink,rose,hoof="ffb69a","f27770","5b3231"
joint("Body",(0,.19,1))
blob("Rump",pink,(0,.35,1.04),(.86,1.1,.83))
for s in (-1,1):
    for k in (0,1):
        y=-.49+k*1.37
        x=s*.55
        joint(("Rear" if k else "")+("Right" if s>0 else "Left"),(x,y,.88))
        t=.32 if s>0 and not k else 0
        loft("Hock",pink,(x,y,0),[(.26+t,.215,.21,0,-t*1.59),(.56+t,.26,.27,0,-t*.7),(1,.34,.35,0,0),(1.29,.23,.29,0,.04)],.64)
        plate("Cloven hoof",hoof,(x,y-.05-t*1.59,.17+t),(.213,.221,.174),(t*115,0,0))
        stud("ffd2ac",(x+s*.28,y,.94),.118,(0,0,90*s))
joint("Tail",(0,1.24,1.21))
tube("Shoot",olive,[(0,1.14,1.18,.099),(0,1.69,1.43,.085),(0,1.8,1.74,.069),(0,1.73,2.04,.057)])
for s in (-1,1):leaf(green if s==1 else lime,(0,1.75,1.89),(.23,.08,.64),(-25,s*53,32))
joint("Head",(0,-.48,1.36))
blob("Cheeks",pink,(0,-.87,1.34),(1.02,.88,.88),e=.91)
blob("Chin","ffd4ad",(0,-1.31,1.12),(.73,.45,.51))
blob("Smile","622032",(0,-1.75,1.04),(.21,.064,.21))
blob("Tongue","ff6866",(0,-1.81,.965),(.127,.029,.081))
eyes(.456,-1.618,1.49,.243,"8e431e")
blob("Snout",rose,(0,-1.84,1.32),(.343,.204,.23))
for s in (-1,1):
    blob("Nostril","85332f",(s*.128,-2.033,1.323),(.054,.027,.101))
    blob("Flop",rose,(s*1.02,-1,1.49),(.338,.29,.46),(21,-s*32,0),.64)
    stud(pink,(s*1.095,-1.309,1.51),.123,(0,s*19,0))
joint("Horns",(0,-.79,2))
loft("Acorn cup","794031",(0,-.79,0),[(1.82,1.07,.997,0,0),(2.11,.99,.91,0,0),(2.39,.77,.69,0,0),(2.52,.36,.35,0,0)],.99,20)
for k in range(2):
    for j in range(12):
        t=pi*(j+.5*k)/6
        d=1-.237*k
        plate("Acorn scale",["a45236","bc6845","934329"][(j+k)%3],(d*sin(t),-.79-d*.94*cos(t),2.02+.29*k),(.277-.068*k,.128,.189),(-22-23*k,0,30*(j+.5*k)))
for j in range(-2,3):
    stud("bf7352",(1.129*sin(j*pi/6),-.79-1.079*cos(j*pi/6),2.025),.094,(-22,0,30*j))
tube("Stem",olive,[(0,-.79,2.38,.119),(0,-.78,2.64,.089),(.09,-.78,2.85,.049)])
for s in (-1,1):leaf(green if s==1 else lime,(0,-.78,2.67),(.24,.076,.78),(0,s*58,15))
# Moss Kong
root("Moss Kong",0,26)
fur,shadow,skin="653f34","402831","947368"
joint("Body",(0,0,1.54))
loft("Barrel chest",fur,(0,0,0),[(.67,.5,.56,0,.45),(1.05,.81,.73,0,.38),(1.87,1.22,.8,0,0),(2.39,1.36,.73,0,-.13),(2.72,.79,.65,0,-.2)],.68)
for s in (-1,1):
    blob("Pectoral",skin,(s*.39,-.71,1.91),(.56,.21,.43),(14,s*11,0),.58)
    tip="Left" if s<0 else "Right"
    joint(tip,(s*.57,.5,1.17))
    blob("Thigh",fur,(s*.62,.57,.94),(.51,.61,.68),(18,0,0),.61)
    plate("Calf",shadow,(s*.69,.81,.52),(.34,.41,.42),(-18,0,0),.095)
    plate("Heel",shadow,(s*.69,.5,.19),(.38,.52,.19),bevel=.083)
    joint("Arm"+tip,(s*1.06,0,2.18))
    loft("Deltoid",fur,(s*1.28,0,0),[(1.23,.43,.51,s*.31,-.36),(1.62,.55,.61,s*.25,-.29),(2.27,.61,.73,0,-.1),(2.59,.47,.64,-s*.13,-.13),(2.81,.22,.3,-s*.17,-.15)],.55)
    for j in range(3):
        leaf([olive,green,lime][j],(s*.61,.18-j*.31,2.8),(.424,.124,1.43-j*.13),(13,s*(105-j*10),0))
    for j in range(3):
        plate("Vine vambrace",[olive,green,olive][j],(s*1.65,-.83+(j-1)*.094,1.16+j*.216),(.613,.614,.19),(23,s*13,0),.075)
    for k in (-1,0,1):
        stud(lime,(s*1.66+k*.31,-1.393,1.33+k*.065*s),.117,(15,s*-14,0))
    for j in (-1,0,1):
        plate("Knuckle",shadow,(s*1.72+.35*j,-1.14,.516+.032*abs(j)),(.195,.424,.49),(19,-j*5,0),.086)
        plate("Curled digit","513736",(s*1.72+.35*j,-1.51,.46),(.17,.17,.302),(14,-j*4,0),.064)
    blob("Thumb",fur,(s*1.2,-1.23,.65),(.25,.38,.39),(-15,s*23,0),.59)
joint("Head",(0,-.71,2.44))
blob("Cranium",fur,(0,-.95,2.62),(.874,.719,.911),e=.66)
blob("Mask",skin,(0,-1.478,2.61),(.747,.324,.65),e=.59)
for s in (-1,1):
    blob("Ear",skin,(s*.841,-1.03,2.55),(.19,.2,.31))
    blob("Concha",shadow,(s*.866,-1.191,2.55),(.123,.087,.207))
eyes(.34,-1.768,2.795,.171,"b85912")
for s in (-1,1):
    plate("Brow",shadow,(s*.32,-1.807,3.058),(.375,.177,.115),(0,-s*20,0),.044)
blob("Muzzle","c29b82",(0,-1.745,2.346),(.561,.226,.449),e=.55)
blob("Roar",ink,(0,-1.943,2.339),(.46,.092,.332),e=.59)
blob("Tongue","eb6050",(0,-2.022,2.174),(.305,.024,.114))
blob("Nose",shadow,(0,-1.931,2.652),(.357,.149,.139))
for s in (-1,1):
    blob("Nare",ink,(s*.146,-2.062,2.649),(.078,.046,.049))
    for k in (-1,1):
        tube("Canine",cream,[(s*.337,-2.017,2.337+k*.246,.084),(s*.307,-2.037,2.337+k*(.048 if k>0 else .127),.014)])
for k in range(-3,4):
    leaf(green if k%2 else lime,(k*.105,-.86,3.12),(.215,.16,.85-.06*abs(k)),(-25,k*18,0))
# Clovercap
root("Clovercap",4.68,24)
frog="92c928"
joint("Body",(0,0,.86))
blob("Haunch",frog,(0,.06,.811),(1.078,.912,.801))
blob("Belly",cream,(0,-.5,.747),(.841,.56,.709))
for s in (-1,1):
    side="Left" if s<0 else "Right"
    joint("Rear"+side,(s*.89,.32,.68))
    blob("Folded leg",green,(s*1.03,.21,.48),(.488,.708,.443),(21,0,s*17),.71)
    stud(lime,(s*1.177,-.392,.547),.116,(14,-s*23,0))
    joint(side,(s*.74,-.415,.785))
    blob("Foreleg",frog,(s*.867,-.733,.441),(.233,.279,.476),(26,-s*21,0))
    for k in (-1,0,1):
        blob("Toe",lime,(s*.927+k*.17,-1.027,.127),(.113,.279,.131),(0,0,k*20))
joint("Head",(0,-.263,1.214))
blob("Jaw",cream,(0,-.463,1.072),(.941,.792,.469))
blob("Smile","702035",(0,-1.191,1.232),(.445,.124,.254))
blob("Tongue","ff7363",(0,-1.308,1.129),(.219,.031,.115))
loft("Frog crown",frog,(0,-.454,0),[(1.288,1.115,.962,0,0),(1.475,1.08,.87,0,0),(1.729,.776,.604,0,0),(1.812,.52,.363,0,0)],.87,20)
for s in (-1,1):
    blob("Eye mound",frog,(s*.74,-.677,1.61),(.449,.474,.509))
    blob("Nostril",olive,(s*.127,-1.348,1.425),(.036,.032,.029))
eyes(.734,-1.03,1.694,.298,"50324b")
joint("Back",(.77,-.35,.34))
tube("Parasol stalk",olive,[(.71,-.56,.24,.081),(1.24,-.61,1.49,.075),(1.42,-.376,2.386,.071),(1.139,-.32,3.07,.066)])
blob("Grasp",frog,(1.216,-.636,1.253),(.237,.238,.213))
pivot.rotation_euler.x=0
joint("Canopy",(1.139,-.32,3.046))
pivot.rotation_euler.x=radians(25)
pivot.rotation_euler.y=radians(9)
for j in range(4):
    for k in (-1,1):
        leaf([lime,green,"9bd332","76a921"][j],(1.139,-.32,3.046),(.411,.126,1.47),(0,91,90*j+14*k+20))
if __name__=="__main__":
    # Render and verify
    bpy.context.view_layer.update()
    bpy.context.preferences.filepaths.save_version=0
    for area in bpy.context.screen.areas:
        if area.type=="VIEW_3D":
            view=area.spaces.active
            view.overlay.show_overlays=False
            view.shading.color_type="MATERIAL"
            view.region_3d.view_distance=11
            view.region_3d.view_location=(0,0,1.85)
            view.region_3d.view_rotation=Vector((0,26,-5)).to_track_quat("-Z","Y")
            view.region_3d.view_perspective="ORTHO"
    bpy.ops.wm.save_as_mainfile(filepath=str(out/"Trio.blend"),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(out/"Trio.glb"),export_apply=True)
    scene.world=bpy.data.worlds.new("Softbox")
    scene.world.color=(.37,.41,.49)
    scene.view_settings.look="AgX - Medium High Contrast"
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.021))
    bpy.context.object.data.materials.append(mat("f5f7ff"))
    def aim(ob,at):
        ob.rotation_euler=(Vector(at)-ob.location).to_track_quat("-Z","Y").to_euler()
    for pos,power,size in [((-4,-5,9),1010,5),((5,-4,5),375,5),((0,4,7),1200,4)]:
        bpy.ops.object.light_add(type="AREA",location=pos)
        light=bpy.context.object
        light.data.energy=power
        light.data.size=size
        aim(light,(0,0,1))
    bpy.ops.object.camera_add(location=(.12,-26,6.83))
    cam=scene.camera=bpy.context.object
    aim(cam,(.12,0,1.84))
    cam.data.type="ORTHO"
    cam.data.ortho_scale=14.77
    scene.render.engine="CYCLES"
    scene.cycles.samples=6
    scene.render.threads_mode="FIXED"
    scene.render.threads=6
    scene.render.resolution_x=1800
    scene.render.resolution_y=660
    scene.render.filepath=str(out/"Trio.png")
    bpy.ops.render.render(write_still=True)
    def check():
        bpy.context.view_layer.update()
        meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
        assert len(meshes)>100 and all(o.data.materials for o in meshes)
        coords=[o.matrix_world @ Vector(v) for o in meshes for v in o.bound_box]
        dims=[max(v[k] for v in coords)-min(v[k] for v in coords) for k in range(3)]
        print("CHECK",len(meshes),dims,sum(len(p.vertices)-2 for o in meshes for p in o.data.polygons),flush=True)
        return dims
    bpy.ops.wm.open_mainfile(filepath=str(out/"Trio.blend"))
    a=check()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(out/"Trio.glb"))
    b=check()
    assert max(abs(x-y) for x,y in zip(a,b))<.08
