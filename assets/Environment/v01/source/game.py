"""Run with Blender -b --factory-startup -P assets/Environment/v01/source/game.py."""
import bpy as b, base64, struct, json, math
from collections import defaultdict
from pathlib import Path
from mathutils import Vector
D=Path(__file__).resolve().parent
out=D.parents[3]/'shared'/'Landscape'
out.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(filepath=str(D/'World.blend'))
scene=b.context.scene
def encode(data):
 return base64.b64encode(data).decode()
def lua(x):
 return json.dumps(x,separators=(',',':')).replace('[','{').replace(']','}')
def xyz(v):
 return (v.x/.28,v.z/.28,-v.y/.28)
zones=['Grasslands','Desert','Frozen Tundra','Volcano','Radioactive Wasteland']
groups=defaultdict(list)
for o in scene.objects:
 if o.type=="MESH":
  for m in list(o.modifiers):
   if m.type=="BEVEL":o.modifiers.remove(m)
 c=o.users_collection[0]
 if o.type!='MESH' or c.hide_render or o.name in zones+['Plaza']:continue
 name=o.name.split('.')[0]
 if name in ['Frame','Upright','Enamel','Route','Boxwood','Petal','Pollen']:continue
 zone=zones.index(c.name.split(' • ')[1])+1 if c.name.startswith('Route') else 1
 key=name.split()[0] if c.name.startswith('05') else ''
 if name in ['Brass seat','Forged column','Mullion','Amber','Lantern']:
  if abs(xyz(o.matrix_world@o.data.vertices[0].co)[0]-29)>2:continue
  key='Lamp'
 if name=='Terracotta weave':key='Weave'
 if name in ['Coping','Slat','Drain','Grate','Pale stepping slab']:key=name
 groups[zone,key].append(o)
def triangles(o,local=False):
 n=len(o.data.loop_triangles)
 name=o.name
 if name.startswith('Terracotta'):ratio=1
 elif local:ratio=min(1,160/max(n,1))
 elif name.startswith(('Scarlet','Acer')):ratio=.023
 elif name.startswith(('Crown','East','West')):ratio=.135
 elif n>1000:ratio=.14
 else:ratio=1
 if name.startswith("Leaf litter"):ratio=.18
 if ratio<1:
  mod=o.modifiers.new('Game','DECIMATE');mod.ratio=ratio
 ev=o.evaluated_get(b.context.evaluated_depsgraph_get());a=ev.data
 verts=[xyz(v.co if local else o.matrix_world@v.co) for v in a.vertices]
 palette=[]
 for m in a.materials:
  color=''.join('%02x'%round(255*min(1,x)**(1/2.2)) for x in m.diffuse_color[:3])
  palette.append((color,m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value>0))
 for t in a.loop_triangles:
  if name.startswith('Terracotta') and (t.normal.z<.9 or not -28.28 <= t.center.x/.28 < 28.28):continue
  if t.area<1e-9:continue
  yield palette[t.material_index],tuple(verts[i] for i in t.vertices)
 if ratio<1:o.modifiers.remove(mod)
# world.py builds closed profiles with a reversed base and a forward cap.
# Reuse vertical profiles by material sequence, ring count and lean direction.
def profiles(objects):
 templates={};static=defaultdict(list)
 for o in objects:
  a=o.data;verts=[Vector(xyz(v.co)) for v in a.vertices]
  palette=[(''.join('%02x'%round(255*min(1,x)**(1/2.2)) for x in m.diffuse_color[:3]),m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value>0) for m in a.materials]
  start=0;first=0
  for f in a.polygons:
   if f.index<first or f.vertices[0]!=start+len(f.vertices)-1 or f.vertices[1]!=f.vertices[0]-1:continue
   r=len(f.vertices);end=a.polygons[f.index+1].vertices[-1]+1
   levels=(end-start)//r
   assert f.index-first==r*(levels-1)
   seq=tuple(a.polygons[first+i*r].material_index for i in range(levels-1))
   rings=[verts[k:k+r] for k in range(start,end,r)]
   vertical=max(v.y for v in rings[0])-min(v.y for v in rings[0])<.001
   points=verts[start:end]
   lo=Vector([min(v[i] for v in points) for i in range(3)])
   hi=Vector([max(v[i] for v in points) for i in range(3)])
   origin=(lo+hi)/2;size=hi-lo
   if vertical and min(size)>.001:
    d=rings[-1][0]-rings[0][0]
    key=(r,seq,round(math.atan2(d.z,d.x)*2/math.pi) if r in (5,6) else 0)
    if key not in templates:templates[key]=([],defaultdict(list))
    poses,chunks=templates[key]
    poses.append([round(v,5) for v in (*origin,0,*(size/8))])
    if len(poses)==1:
     rings=[[[(v[i]-origin[i])*8/size[i] for i in range(3)] for v in ring] for ring in rings]
    else:rings=[]
   else:
    chunks=static
    rings=[ring[::2] if r>=8 else ring for ring in rings]
   if rings:
    for k,ring in enumerate(rings):
     color,lit=palette[seq[max(0,k-1)]]
     target=chunks[lit,0]
     if k:
      prev=rings[k-1]
      for j,v in enumerate(ring):
       target.extend([(color,(prev[j-1],prev[j],v)),(color,(prev[j-1],v,ring[j-1]))])
     if k==levels-1 or k==0:
      cap=ring if k else ring[::-1]
      for j in range(2,len(cap)):target.append((color,(cap[0],cap[j-1],cap[j])))
   start=end;first=f.index+2
  assert start==len(verts),o.name
 return [([],static),*templates.values()]
for zone in range(1,6):
 batches=[]
 for (z,key),objects in groups.items():
  if z!=zone:continue
  placements=[]
  if key=='Lamp':
   placements=[[i*(29+43*j)-29,0,0,0,1] for i in [-1,1] for j in range(4)]
  elif key=='Weave':
   placements=[[i*56.56,0,0,0,1] for i in range(-3,4)]
  elif key:
   for o in objects:
    placements.append([round(x,5) for x in (*xyz(o.location),o.rotation_euler.z,o.scale.x)])
   objects=objects[:1]
  chunks=defaultdict(list)
  for o in (objects if zone==1 else []):
   for (color,lit),face in triangles(o,bool(key) and key not in ("Lamp","Weave")):
    sector=math.floor(face[0][0]/175) if not key else 0
    chunks[lit,sector].append((color,face))
  for placements,chunks in (profiles(objects) if zone>1 else [(placements,chunks)]):
   for (lit,_),faces in chunks.items():
    for j in range(0,len(faces),8500):
     chunk=faces[j:j+8500]
     low=[min(p[i] for _,f in chunk for p in f) for i in range(3)]
     high=[max(p[i] for _,f in chunk for p in f) for i in range(3)]
     center=[(a+d)/2 for a,d in zip(low,high)]
     vertices={};colors={};indices=bytearray()
     for color,f in chunk:
      coords=[tuple(round((v[i]-center[i])*128) for i in range(3)) for v in f]
      if len(set(coords))<3:continue
      ids=[vertices.setdefault(v,len(vertices)) for v in coords]
      indices.extend(struct.pack('<HHHB',*ids,colors.setdefault(color,len(colors))))
     if not indices:continue
     raw=b''.join(struct.pack('<hhh',*v) for v in vertices)
     batches.append([['Glow' if lit else key or 'Bank',[0,0,0],list(colors),encode(raw),encode(indices)],center,placements])
 data='return '+lua(batches)+'\n'
 print(zone,len(batches),len(data),flush=True)
 (out/f'Zone{zone}.luau').write_text(data)
