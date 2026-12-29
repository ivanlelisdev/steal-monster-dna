from pathlib import Path
import math, bpy
from pack_atlas import export_atlas

assets = Path(__file__).resolve().parent
for idx, name, source, height in [
    (18, "Icefang", "IcefangStudio", 3.1),
    (42, "Frostbite", "FrostbiteStudio/Turnaround/FrostbiteV4", 4.2),
]:
    bpy.ops.wm.open_mainfile(filepath=str(assets/source/(name+".blend")))
    scene = bpy.context.scene
    rig = next(o for o in scene.objects if o.type == "ARMATURE")
    rig.rotation_euler.z = -math.pi/2
    scene.frame_set(1)
    groups, pivots = {}, {}
    for o in rig.children:
        key = o.vertex_groups[0].name
        side = "Left" if key.endswith(".L") else "Right"
        if key.startswith(("Upper", "Lower", "Foot")):
            rear = "Rear" in key
            part = ("Rear" if rear else "") + side
            key = ("UpperRear" if rear else "UpperFront") + key[-2:]
        elif key.startswith(("Wing","Carpal","Fan")):
            part, key = "Wing"+side, "Wing"+key[-2:]
        elif key.startswith("Ear"): part = key = "Head"
        elif key.startswith("Tail"): part = key = "Tail"
        elif key in ("Spine","Neck"): part, key = "Body", "Spine"
        else: part = key
        x,y,z = rig.matrix_world @ rig.data.bones[key].head_local
        pivots[part] = (-x,z,y)
        groups.setdefault(part,[]).append(o)
        for mod in list(o.modifiers):
            if mod.type == "BEVEL": o.modifiers.remove(mod)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    def points(group):
        return [o.matrix_world@v.co for o in group for v in o.evaluated_get(dg).data.vertices]
    scale = height/max(v.z for v in points(rig.children))
    for part, group in groups.items():
        vs = points(group)
        print(name,part,[round(x*scale,3) for x in pivots[part]],[round((fn(v.y for v in vs)-pivots[part][2])*scale,3) for fn in (min,max)],round(min(v.z for v in vs)*scale,3),flush=True)
    assert len(groups) == (8 if idx == 18 else 10)
    export_atlas(assets.parent/f"shared/Geometry/{idx}.txt",name,groups,pivots,scale,{})
