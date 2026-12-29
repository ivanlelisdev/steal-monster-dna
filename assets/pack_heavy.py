from pathlib import Path
import math
import bpy
from pack_atlas import export_atlas

assert bpy.app.background
assets = Path(__file__).resolve().parent
for idx, name, height in [(17,"Tuskberg",3.65),(29,"Rhino",3.25),(41,"Tectonus",4.1)]:
    bpy.ops.wm.open_mainfile(filepath=str(next((assets/(name+"Studio")).glob("*.blend"))))
    scene = bpy.context.scene
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    rig.rotation_euler.z = -math.pi / 2
    scene.frame_set(1)
    groups, pivots = {}, {}
    for ob in rig.children:
        key = ob.vertex_groups[0].name
        if key.startswith(("Upper","Lower","Foot")):
            end = key[-2:]
            key = ("UpperRear" if "Rear" in key else "UpperFront")+end
            part = ("Rear" if "Rear" in key else "")+("Left" if end==".L" else "Right")
        elif key.startswith("Trunk") or len(ob.vertex_groups)==5:
            key, part = "Trunk.1", "Trunk"
        elif key.startswith("Ear"):
            part = key = "Head"
        elif key in ("Neck","Spine"):
            part, key = "Body","Spine"
        else:
            part = key
        x,y,z = rig.matrix_world @ rig.data.bones[key].head_local
        pivots[part] = (-x,z,y)
        groups.setdefault(part,[]).append(ob)
        for mod in ob.modifiers:
            if mod.type=="BEVEL": mod.segments=1
    assert pivots["Left"][0]<0<pivots["Right"][0], pivots
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    top=max((o.matrix_world@v.co).z for o in rig.children for v in o.evaluated_get(dg).data.vertices)
    print(name,top,pivots,flush=True)
    export_atlas(assets.parent/f"shared/Geometry/{idx}.txt",name,groups,pivots,height/top,{})
