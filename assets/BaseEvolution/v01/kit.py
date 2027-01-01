exec((__import__('pathlib').Path(__file__).with_name('build.py')).read_text().split('for level in args[1:]:')[0])
def writekit():
 import hashlib
 root=B.objects.new("BaseRoot",None);s.collection.objects.link(root)
 def socket(name,xyz,parent=root):
  o=B.objects.new(name,None);s.collection.objects.link(o);o.location=xyz;o.parent=parent;o.empty_display_size=.24
  return o
 library=B.collections.new('Reusable modules â€¢ local origin');s.collection.children.link(library)
 for o in parts.values():
  library.objects.link(o);s.collection.objects.unlink(o)
 library.hide_render=True;library.hide_viewport=True
 anchors=[socket(k,p) for k,p in {'OwnerSign':(0,-24,13),'PenUpgrade':(-12,-25,2),'ChamberUpgrade':(23.28,-21,2),'Entrance':(0,-24,0),'Spawn':(0,-14,0),'Treadmill':(-21,-17,0),'GateFX.L':(-8,-24,7),'GateFX.R':(8,-24,7)}.items()]
 for i in range(3):
  for name,z,y in [('Origin',0,0),('Sample',5.4,0),('Scan',2.6,0),('Bubble',2.5,0),('Timer',1.5,-3.1),('Step',.42,-5.5),('Approach',0,-7.5),('Light',8.25,0)]:
   anchors.append(socket(f'Tube0{i+1}_{name}',(26.78-i*7,y-16,z)))
 layouts={}
 for c in [1,3,2]:
  state(c)
  layouts[c]=[[o.data.name,*[round(v,3) for v in o.location],round(o.rotation_euler.z,5)] for o in mods if not o.hide_render]
 for o in mods:
  o.parent=root
  if o.data.name=='Sample':
   for f,r in [(1,0),(31,pi),(61,tau)]:
    o.rotation_euler.z=r;o.keyframe_insert(data_path='rotation_euler',frame=f)
  if o.data.name=='Scan':
   for f,z in [(1,2.6),(31,8.1),(61,2.6)]:
    o.location.z=z;o.keyframe_insert(data_path='location',frame=f)
   if o.location.x>25:o.hide_set(False);o.hide_render=False
  if o.data.name=='FX':
   for f,z in [(1,0),(31,.52),(61,0)]:
    o.delta_location.z=z;o.keyframe_insert(data_path='delta_location',frame=f)
 s.frame_end=60;s.render.fps=30;s.frame_set(16)
 s.render.resolution_x=2480;s.render.resolution_y=520
 for screen in B.screens:
  for area in screen.areas:
   if area.type=='VIEW_3D':
    space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.color_type='MATERIAL'
 s.render.filepath='//../renders/'+tag
 b.ops.wm.save_as_mainfile(filepath=str(base/'source'/(tag+'.blend')),compress=True)
 b.ops.wm.open_mainfile(filepath=str(base/'source'/(tag+'.blend')))
 assert B.objects.get('Tube01_Timer') and B.objects['Tube'].data.uv_layers.active
 b.ops.object.select_all(action='DESELECT')
 lib=B.collections[libraryname];lib.hide_render=False;lib.hide_viewport=False
 b.context.view_layer.update()
 exec((base/'palette.py').read_text(),globals())
 pack(list(lib.objects))
 stats={}
 for o in list(lib.objects):
  o.hide_set(False);o.hide_render=False;o.select_set(True)
  stats[o.name]=[len(o.data.loop_triangles),len(o.data.materials),[round(q,3) for q in o.dimensions]]
 for o in B.objects:
  if o.type=='EMPTY':o.select_set(True)
 out=base/'exports'/(tag+'.glb')
 b.ops.export_scene.gltf(filepath=str(out),export_format='GLB',use_selection=True,export_animations=False,export_yup=True)
 b.ops.wm.read_factory_settings(use_empty=True)
 b.ops.import_scene.gltf(filepath=str(out))
 problems=[]
 for k,(t,m,d) in stats.items():
  o=B.objects.get(k)
  if not o or not o.data.uv_layers.active or len(o.data.loop_triangles)!=t or len(o.data.materials)!=m or max(abs(x-y) for x,y in zip(d,o.dimensions))>.01 or o.location.length>.001:problems.append(k)
 assert abs(B.objects['Tube01_Timer'].location.x-26.78)<.01
 print('QA',tag,problems,flush=True)
 return dict(modules=stats,layouts=layouts,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),issues=problems)

libraryname='Reusable modules â€¢ local origin'
for lev in args[1:]:
 n=int(lev);tag=f'L{n:02}';build();state(2);view(0,-22,5.46,70)
 info=dict(depth=depth,capacity=n+2,homes=homes())
 info.update(writekit())
 (base/'exports'/(tag+'.json')).write_text(json.dumps(info,indent=1))
