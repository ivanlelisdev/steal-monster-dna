from pathlib import Path
import zipfile,json,struct
p=Path('Delivery/Frostbite.glb').read_bytes()
d=json.loads(p[20:20+struct.unpack_from('<I',p,12)[0]])
tri=sum(d['accessors'][part['indices']]['count']//3 for part in d['meshes'][0]['primitives'])
joints=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
assert set(['Wing.L','Wing.R','Jaw','Fan.R','Root','Spine','Head'])<=set(joints)
assert len(d['images'])>=4
qa=Path('lastqa').read_text()
assert 'isolated set()' in qa and 'intersections []' in qa
ex=Path('lastexport').read_text()
assert 'Jaw OK' in ex and 'Reimport' in ex and 'Traceback' not in ex
size=next(x for x in ex.splitlines() if x.startswith('Reimport'))
Path('Readme.txt').write_text(f"""FROSTBITE    /    Icefang x Pyro Drake
Blender 4.3    |    metric    |    +X forward    |    Z up

Open Frostbite.blend. Frame 1 is neutral. Frame 34 is the comparison pose.
Select the Frostbite armature. Jaw Open in Object Custom Properties ranges from 0 to 1.
This property is keyed in the study. Key your edit or unlink the action to pose independently.
Wing, Carpal and Fan bones articulate each wing. Frostfire veins are separate editable meshes.
The 1.80 m scale guide is hidden. Enable its collection to inspect beside the model.

30 fps pose study
1 rest, 12 brace, 25 pounce, 34 bite, 42 recoil, 51 greet, 61 settle,
71-101 stride, 111 watch, 121 rest. These are poses on one timeline, not game loops.

Editable material and UV source in Blender. Delivery includes the optimized skinned GLB,
baked jaw animation and 1024 px PBR maps. The GLB has one atlas material.
{tri} triangles, {len(joints)} bones. Reimport dimensions in meters, X length, Y wingspan, Z height
{size}
{qa.splitlines()[0]}
{qa.splitlines()[1]}
Checks cover mesh contact at rest, lowest foot height and saber versus paws, chin,
gums and tongue during the study. They do not establish full collision clearance.
The comparison uses the original art and the supplied six-view sheet. The attack opens the far wing. Orthographic studies level the wings for inspection.
No Roblox species ID assigned. No in-engine integration or gameplay testing.
""")
with zipfile.ZipFile('Frostbite.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
 for f in ['Readme.txt','Frostbite.blend','Comparison.png','Views.png','Portrait.png','Profile.png','Head-Comparison.png','Turnaround.png','Six-Angle-Comparison.png','Frostbite-Turnaround.png','views.py','board.py','turn.py','compare.py','sheet.py','Reference.png','Concept.png','frost.py','export.py','check.py','validate.py',*Path('Delivery').glob('Frostbite*')]:z.write(f)
with zipfile.ZipFile('Frostbite.zip') as z:assert z.testzip() is None
print(size,tri,len(joints))


