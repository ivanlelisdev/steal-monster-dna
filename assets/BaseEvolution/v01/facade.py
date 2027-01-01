"""High-detail facade review. Run with Blender in v01, writes only v02."""
from pathlib import Path
rootdir=Path(__file__).resolve().parent
exec((rootdir/'build.py').read_text().split('for level in args[1:]:')[0])
study=(rootdir/'research.py').read_text()
def enrich():
 global n,cam,s
 os.chdir(base.parent/'v02')
 ctx=globals()
 exec(study[study.index('s.cycles.samples='):study.index('def post(')],ctx)
 exec(study[study.index('# Modular environment'):study.index('view(-.14')],ctx)
 for ob in list(s.objects):
  if ob.name.startswith('Far'):
   ob.data.materials[0]=A if 'rail' in ob.name else D if 'post' in ob.name else H
 for o in mods:
  k=o.data.name
  if k.startswith('Rail') and abs(o.location.x)>=31 and abs(o.rotation_euler.z)>.1 or o.location.y>-10 or abs(o.location.x)>31 and o.location.y!=-24 or k in ('Sill','Sample','Glass','Scan','Console','FX') or 'filler' in o:
   o.hide_render=True
   continue
  if k in ('Tube','Dock2'):o.location.y=-24
  if k=='Tube' and not o.hide_render:
   o.location.x=20+(o.location.x-23.28)
  if k=='Dock2':o.location.x=20
  if k=='FencePost' and o.location.x>0:o.hide_render=True
  if k=='GateL':o.location.x=-6.7
  if k=='GateR':o.location.x=6.7
  if k=='Arch':o.scale.x=.84
  if k=='Rail08' and o.location.x==-16:o.scale.x=1.16
  if k=='FencePost' and o.location.x==-32:o.location.x=-31
  if k=='Rail08' and o.location.x==-32:o.location.x=-31;o.scale.x=.88
  if k=='FencePost' and o.location.x<0 and o.location.y==-24:o.scale.x=1.18;o.scale.z=1.08;o.rotation_euler.z=0
  if not o.hide_render:
   for p in o.data.polygons:p.use_smooth=True
   md=o.modifiers.new('Machined highlights','WEIGHTED_NORMAL');md.keep_sharp=True
 for o in list(s.objects):
  if o.name in ('Set','Studs'):o.hide_render=True
  if o.name.startswith('Far'):o.location.y-=24
 for o in list(s.objects):
  if o.name.startswith(('Set.','Studs.')):o.location.y-=24
 for a in (-1,1):
  x=20+3.46*a
  for z,r,h,m in [(2.23,2.78,.19,H),(2.48,2.63,.11,D),(2.64,2.57,.15,L),(8.19,2.57,.13,L),(8.34,2.67,.15,H)]:
   shell('Sealed collar',x,-24,z,r,h,m,.05)
  for j in range(9):
   t=j*pi/8
   shell('Bolt',x+2.72*cos(t),-24-2.72*sin(t),2.62,.107,.121,chrome,.02)
  if n in (3,7,8,9):
   for j in range(-5,6):
    t=j*.229
    block('Heat sink',x+3.03*sin(t),-24-3.03*cos(t),9.26,.28,.22,.45,L if j%2 else deep,.08)
  if n in (2,6):
   for j in range(11):
    t=j*pi/10
    if n==2:leaf(x,-24,10.58,3.22*cos(t),-3.22*sin(t),-.84,.74,P if j%2 else F)
    else:ball(x+2.56*cos(t),-24-2.56*sin(t),9.66,.41+.17*sin(7*j),ice)
   done('Overhang',.02)
  if n==10:
   for j in range(8):ball(x+2.82*cos(j*pi/7),-24-2.82*sin(j*pi/7),9.72,.12,Y)
   done('Orbit lights',0)
  if n in (11,12):
   for j in (-1,1):
    for h in range(3):
     sweep('Filigree',[(x+j*(.22+2.46*t),-26.65+.48*t,1.62+.26*h+.37*t*t) for t in (0,.2,.4,.6,.8,1)],.08,G)
  tone=mat('Deep water','007288' if n!=8 else '1C6844',.21,.18)
  for j in range(-69,69):
   geom([(x+2.42*sin(k*.022),-24+2.42*cos(k*.022),z) for k,z in [(j,2.54),(j+1,2.54),(j+1,8.34),(j,8.34)]],[(0,1,2,3)],tone)
  done('Reflection',0)
  shell('Sightglass',x,-24,5.42,2.53,5.84,mat('Tint','04A6CF',.08,.06,.22),.026)
  for j in (-1,1):
   sweep('DNA',[(x+j*.96*sin(i*pi/80),-24+j*.96*cos(i*pi/80),2.71+i*.034) for i in range(161)],.098,mint if n<7 else L)
   sweep('Rim',[(x+j*2.34,-24.99,z) for z in (2.64,8.18)],.028,Q)
  for j in range(17):
   u=(j+.5)*tau/17
   tube((x-cos(u)*0+sin(u)*.96,-24+.96*cos(u),2.88+j*.319),(x-.96*sin(u),-24-.96*cos(u),2.88+j*.319),.031,Q,10)
   ball(x+1.84*cos(j*3.9),-24+1.84*sin(j*3.9),2.93+j*.3,.042+.033*(j%4),Q,10)
  done('Links',0)
  block('Foot',20+a*8.52,-24,.73,1.4,7.98,1.46,A,.21)
  block('Slot',20+a*8.52,-28,.76,.91,.16,.21,L,.07)
  if n in (2,5,7,9,11,12):
   for i in range(6):
    t=i*2.388;y=-25.73
    ball(a*(6.64+1.74*cos(t)),y,5.58+i*.68,.069 if i%2 else .106,Y if n in (2,11) else L)
   done('Sparks',0)
 for o in list(s.objects):
  if o.name.startswith('Softbox'):o.location.y-=24
 block('Pedestal',20,-27.48,1.68,3,1.29,1.12,H,.13)
 for y,z,w,t,h,m in [(-27.3,2.56,3.2,.94,2.01,H),(-27.77,2.81,2.91,.18,1.6,K),(-27.88,2.87,2.61,.14,1.29,X),(-27.97,2.93,.95,.07,.26,W),(-27.97,2.93,.26,.07,.95,W)]:
  o=block('Console detail',0,0,0,w,t,h,m,.08);o.location=(20,y,z);o.rotation_euler.x=-.54
 for j in range(3):
  block('Center step',20,-29.42+j*.63,.24+j*.46,4.18,.96,.48,ice,.07)
  block('Step strip',20,-29.42+j*.63,.49+j*.46,3.78,.68,.065,D,.018)
 exec((rootdir/'ornaments.py').read_text(),globals())
 view(-.68,-24,5.45,65.3,.082);cam.data.dof.aperture_fstop=.045
 s.render.resolution_x=2500;s.render.resolution_y=505;s.render.resolution_percentage=100
 s.render.filepath='//'+tag+'.png'
 b.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/(tag+'.blend')),compress=True)
 b.ops.render.render(write_still=True)
 os.chdir(base)
for j in args[2:]:
 n=int(j);tag=f'L{n:02}'
 build();state(2);enrich()
