from pathlib import Path
import bpy, math
from pack_atlas import export_atlas
assets=Path(__file__).resolve().parent
for idx,name,source,height in [(5,"Bramble","BrambleStudio/Bramblehorn",3.4),(20,"Coal","CoalclawStudio/Coalclaw",1.85),(40,"Thorn","ThornStudio/V3/Thornclaw",4.05)]:
    bpy.ops.wm.open_mainfile(filepath=str(assets/(source+".blend")))
    scene=bpy.context.scene
    rig=next(o for o in scene.objects if o.type=="ARMATURE")
    rig.rotation_euler.z=-math.pi/2
    scene.frame_set(1)
    groups,pivots={},{}
    for o in rig.children:
        key=o.vertex_groups[0].name
        side="Left" if key.endswith(".L") else "Right"
        if key.startswith(("Upper","Lower","Foot","Inner","Outer","Dewclaw")):
            rear="Rear" in key
            part=("Rear" if rear else "")+side
            key=("UpperRear" if rear else "UpperFront")+key[-2:]
        elif key.startswith(("Coxa","Shin","Point")):
            part=side+key[-3]
            key="Coxa"+key[-3:]
        elif key.startswith(("Palm","Elbow","Pincer")):
            part=("Pincer" if key.startswith("Pincer") else "Arm")+side
            key=("Pincer" if part.startswith("Pincer") else "Elbow")+key[-2:]
        elif key.startswith(("Brow","Carapace")): part,key="Head","Carapace"
        elif key.startswith("Ear"): part=key="Head"
        elif key.startswith("Tail"): part=key="Tail"
        elif key in ("Spine","Neck"): part,key="Body","Spine"
        else: part=key
        x,y,z=rig.matrix_world@rig.data.bones[key].head_local
        pivots[part]=(-x,z,y)
        groups.setdefault(part,[]).append(o)
        for mod in o.modifiers:
            if mod.type=="BEVEL":mod.segments=1
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    def points(group):
        return [o.matrix_world@v.co for o in group for v in o.evaluated_get(dg).data.vertices]
    scale=height/max(v.z for v in points(rig.children))
    for part,group in groups.items():
        vs=points(group)
        print(name,part,len(vs),[round((fn(v.y for v in vs)-pivots[part][2])*scale,3) for fn in (min,max)],round(min(v.z for v in vs)*scale,3),flush=True)
    export_atlas(assets.parent/f"shared/Geometry/{idx}.txt",name,groups,pivots,scale,{})
