exec((__import__('pathlib').Path(__file__).with_name('build.py')).read_text().split('for level in args[1:]:')[0])
cache=Path(os.environ["TEMP"])/'BaseEvolutionMotionV1'
cache.mkdir(exist_ok=True)
def clamp(t):
 u=max(0,min(1,t));return u*u*(3-2*u)
def preview(name,i,w,h):
 render(cache/(name+f'{i:03}'),w,h)
for n in map(int,args[1:]):
 tag=f'L{n:02}'
 build();state(2)
 s.cycles.samples=4;s.cycles.max_bounces=2
 view(0,-22,5.45,70,.105);cam.data.dof.use_dof=False
 # Contained motes, rail pulse and a moving scan. One idle tube, one busy.
 for k in range(12):
  if n==6:gem(-.09,0,0,.11,.27,I)
  elif n==9:path([(v*.42,0,.22*sin(v*11)) for v in range(5)],.041,Q)
  else:ball(0,0,0,.073+(k%3)*.04,Y if n in (2,3,7,11) else L,6)
  o=finish('Mote',0);o['seed']=k
 for a in (-1,1):
  plate([(a*x,z) for x,z in [(0,.26),(.58,.73),(1.74,.87),(1.31,.23),(1.45,-.33),(.69,-.12),(.39,-.52),(0,-.36)]],0,.23,K)
  gem(a*.23,0,.18,.21,.65,K,a*.18)
 ball(0,0,.16,.44,K);ball(0,0,-.42,.41,K)
 bat=finish('Scan silhouette',.025);bat.location=(26.78,-17.64,5.44)
 for i in range(16):
  u=i*tau/16
  bat.location.z=5.46+.25*sin(u)
  bat.hide_render=i<4 or i>12
  for o in s.objects:
   if 'seed' not in o:continue
   k=o['seed'];a=(i/16+k*.618)%1
   o.location=(-29+22*a,-25.07,3.62 if k%2 else 1.43)
   if n in [2,5,6,7,8,11]:
    o.location=(-23+14*sin(k*3.93)+.53*cos(u),-25,2+5*(1-a if n==6 else a))
   if n in [10,12]:
    o.location=((8 if k%2 else -8)+2*cos(u+k),-24+2*sin(u+k),7.91+.8*sin(u+k*3.7))
   o.scale=(max(.04,sin(pi*a)),)*3
  L.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.75+1.3*sin(u*(3 if n==9 else 1))
  for o in mods:
   key=o.data.name
   if key=='Sample':o.rotation_euler.z=u
   if key=='Scan' and o.location.x>25:
    o.hide_render=False;o.location.z=5.36-2.66*cos(u)
   if key=='FX':
    o.delta_location.z=.71*sin(u)
    o.rotation_euler.z=u
    o.scale.xyz=(1,1,.27+.66*abs(sin(u))) if n!=9 else (1,1,2+1.4*sin(7*u))
  preview(tag,i,880,192)
 for o in s.objects:
  if 'seed' in o or o==bat:o.hide_render=True
 if n==3:
  view(18,-18,5,37,.32,.24);cam.data.dof.use_dof=False
  for i in range(48):
   c=1 if i<10 else 2 if i<30 else 3
   state(c)
   t=clamp((i-(10 if c==2 else 30))/11) if c>1 else 1
   for o in mods:
    if o.data.name in ('Tube','Glass','Scan','Sample'):
     o.delta_location.z=-11*(1-t) if abs(o.location.x-(33.78-7*c))<.1 else 0
     if o.data.name=='Sample':o.rotation_euler.z=i*.17
   preview('add',i,768,368)
 if n==7:
  view(0,7,0,93,1.07,.25)
  for i in range(48):
   t=clamp((i-7)/31)
   for o in mods:
    y=o.location.y
    if y==36:o.delta_location.y=-12*(1-t)
    elif y>=16 and abs(o.location.x)>31:
     # Keep every side section connected to the moving back.
     if o.data.name.startswith('Rail'):
      start=y if o.location.x>0 else y-int(o.data.name[-2:])
      length=int(o.data.name[-2:])
      extent=max(.001,min(length,24+12*t-start))
      o.scale.x=extent/length
      if o.location.x<0:o.delta_location.y=extent-length
     else:o.hide_render=y>=24+12*t-.01
    if o.data.name=='Sample':o.rotation_euler.z=i*.21
   preview('expand',i,648,568)
