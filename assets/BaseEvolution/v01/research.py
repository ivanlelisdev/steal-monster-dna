"""Research lab Â· close study, 26 reference pixels per stud."""
exec((__import__('pathlib').Path(__file__).with_name('build.py')).read_text().split('for level in args[1:]:')[0])
n=1;b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;init();setup();begin()
os.chdir(base.parent);Path('v02').mkdir(exist_ok=True);os.chdir('v02')
s.cycles.samples=int(args[1]);s.cycles.max_bounces=6;s.cycles.diffuse_bounces=1;s.view_settings.exposure=-.49
for o in list(B.objects):
 if o.type=='LIGHT':B.objects.remove(o,do_unlink=True)
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.81,.79,1,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.5
def area(x,y,z,size,energy,color):
 d=B.lights.new('Studio strip','AREA');d.energy=energy;d.shape='RECTANGLE';d.size=size;d.size_y=size*.42;d.color=color
 o=B.objects.new('Softbox',d);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler=V((x,y,z-4)).to_track_quat('Z','Y').to_euler()
area(-22,-21,34,22,21700,(1,.87,.78));area(19,-17,23,20,11900,(.72,.85,1));area(0,9,18,42,24500,(.73,.88,1))
ink=mat('Blue ABS','1546C1',.16);deep=mat('Indigo gasket','10285C',.24);blue=mat('Azure','0563EF',.14);ice=mat('Cool white','F3F6FF',.035)
chrome=mat('Satin steel','C6CCD5',.58);rub=mat('Elastomer','111A30');power=mat('Electric','00DFFF',0,2.6);mint=mat('Bio','83FFFF',0,4.2)
for m in [ink,blue,ice,deep]:
 p=m.node_tree.nodes['Principled BSDF'].inputs;p['Coat Weight'].default_value=.24;p['Roughness'].default_value=.28
def done(name,r=.04):
 o=finish(name,0)
 if r:
  md=o.modifiers.new('Edge highlights','BEVEL');md.width=r;md.segments=4;md.limit_method='ANGLE';md.angle_limit=.4;md.harden_normals=True
 for p in o.data.polygons:p.use_smooth=True
 md=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');md.keep_sharp=True
 return o
def block(name,x,y,z,w,t,h,m,r,cut=0):
 box(x,y,z,w,t,h,m,cut);return done(name,r)
def shell(name,x,y,z,r,h,m,bv=.07,front=False):
 (disc if front else cyl)(x,y,z,r,h,m,64);return done(name,bv)
def sweep(name,pts,r,m):
 cr=B.curves.new(name,'CURVE');cr.dimensions='3D';cr.resolution_u=12;cr.bevel_depth=r;cr.bevel_resolution=5;cr.use_fill_caps=True
 sp=cr.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,v in zip(sp.points,pts):p.co=(*v,1)
 cr.materials.append(m);o=B.objects.new(name,cr);s.collection.objects.link(o);return o
def pipe(x,y,z,a,l,w,m):
 sweep('Molded return',[(x,y,z-2.17)]+[(x+a*1.03*(1-cos(i*pi/48)),y,z+1.03*sin(i*pi/48)) for i in range(25)]+[(x+a*l,y,z+1.03)],w,m)
def post(x,q):
 def at(z,r,h,m,be=.075):shell('Bollard',x,0,z*q,r*q,h*q,m,be)
 at(.48,1.33,.94,ink,.16);at(.12,1.24,.21,deep)
 at(2.82,1,4.17,ice,.13);at(.974,1.065,.102,deep,.023)
 at(4.92,1.14,.6,ice,.104);at(5.27,1.02,.138,deep,.032);at(5.52,1.01,.54,ink,.16)
 if q==1:
  cyl(x,0,5.86,.96,.41,ink,64,.53);done('Soft cap',.083)
 for y,r,h,m in [(-.97,.8,.37,ice),(-1.21,.65,.18,deep),(-1.3,.55,.12,blue),(-1.36,.413,.13,power)]:
  shell('Power socket',x,y*q,2.91*q,r*q,h*q,m,.05,True)
for x in [-30,-22,-14]:post(x,1)
for x in [-6,6]:post(x,1.22)
for x in [-26,-18,-10]:
 for z in (1.63,4.02):
  block('Rail',x,0,z,6.4,.74,.78,ice,.135)
  for a in [-1,1]:
   t=x+3*a
   block('Rail clamp',t,0,z,1.14,1.29,1.15,ink,.14,.19)
   disc(t,-.73,z,.28,.22,chrome,6);done('Hex lock',.035)
for a in [-1,1]:
 sweep('Inner arch',[(a*5.98*cos(j*pi/48),.5,5.71+3.19*sin(j*pi/48)) for j in range(25)],.48,ink)
 block('Reinforced stile',6*a,.63,3.59,3.13,1.72,6.52,ink,.23)
 pipe(6*a,0,8.2,-a,4,.61,ink)
 shell('Foot collar',6*a,0,7.14,.78,.44,chrome)
 for j in (3.48,3.89):
  tube(((j-.16)*a,0,9.23),((j+.16)*a,0,9.23),.733,chrome,48);done('Hub band',.05)
 for j in (1.35,1.61):
  tube((6*a,0,8.2-j+.8),(6*a,0,8.2-j+.92),.68,deep,48);done('Seal',.022)
def shield(q,y,t,m):
 plate([(x*q,y0*q+9.15) for x,y0 in [(-3.61,1.09),(-1.3,1.77),(1.3,1.77),(3.61,1.09),(2.67,-1.68),(-2.67,-1.68)]],y,t,m);done('Shield',.12)
shield(1,0,1.69,ice);shield(.87,-.84,.32,ink)
for a in (-1,1):
 for x,z in [(3.03,10.05),(2.37,7.99)]:shell('Fastener',a*x,-1.03,z,.123,.096,chrome,.032,True)
sweep('Helm',[(.65*cos(i*tau/48),-1.17,9.36+.65*sin(i*tau/48)) for i in range(49)],.108,ice)
for i in range(8):
 u=i*tau/8;tube((0,-1.18,9.36),(.94*cos(u),-1.18,9.36+.94*sin(u)),.066,ice,12)
done('Spokes',.022);shell('Hub',0,-1.27,9.36,.205,.16,ice,.04,True)
block('Lintel',0,-.97,7.85,4.46,.36,.46,deep,.18);block('Light',0,-1.18,7.85,4.1,.14,.22,power,.065)
# Continuous pair platform. End cheeks and lids are independently serviceable.
for z,w,h,m in [(.27,20,.54,deep),(.87,20,1.12,ice),(1.47,19.47,.13,chrome)]:
 block('Dock',20,0,z,w,6.85,h,m,.19)
for a in (-1,1):
 x=20+3.46*a
 block('Bumper',20+6.37*a,-3.28,.83,5.7,.68,1.32,ink,.19,.28)
 block('Bumper recess',20+6.37*a,-3.66,.88,3.54,.18,.66,deep,.073)
 block('Indicator',20+6.37*a,-3.8,.88,3.12,.16,.29,power,.073)
 block('Stringer',20+a*3.17,-4.03,.76,.64,2.19,1.55,ice,.15)
 pipe(20+8.76*a,0,3.94,-a,3.31,.46,ink)
 for z in (1.85,3.36):shell('Union',20+8.76*a,0,z,.57,.46,chrome)
 for z,r,h,m in [(1.86,3.16,.69,ink),(2.42,3.05,.62,ice),(2.77,2.77,.14,deep),(2.87,2.6,.11,mint),(8.6,2.63,.23,mint),(8.84,2.79,.37,deep),(9.51,3.15,1.1,ink),(10.13,2.96,.36,blue),(10.39,2.85,.46,ice),(10.68,2.13,.29,ice),(10.85,1.82,.26,ice)]:
  shell('Reactor casing',x,0,z,r,h,m,.14 if h>.45 else .048)
 for t in (-1.17,0,1.17):
  for r,h,col in [(3.146,.24,deep),(3.39,.127,power)]:
   sweep('Inset',[(x+r*sin(t+j*.043),-r*cos(t+j*.043),9.54) for j in range(-9,10)],h,col)
 block('Top catch',x,-2.67,10.35,1.43,.6,.47,blue,.15)
 for j in range(10):
  t=j*tau/10;shell('Lid bolt',x+2.44*cos(t),2.44*sin(t),10.63,.113,.107,M,.023)
 glass=mat('Glass','009DAC',.07,.08,.23)
 p=glass.node_tree.nodes['Principled BSDF'].inputs;p['Roughness'].default_value=.145;p['Coat Weight'].default_value=.7
 shell('Sight glass',x,0,5.72,2.54,5.7,glass,.025)
 # Cylindrical blue backing, with an open 220 degree viewing window.
 pool=mat('Lagoon','007383',.19,.14)
 for j in range(-69,69):
  geom([(x+2.42*sin(k*.022),2.42*cos(k*.022),z) for k,z in [(j,2.85),(j+1,2.85),(j+1,8.59),(j,8.59)]],[(0,1,2,3)],pool)
 done('Back reflector',0)
 for side in [-1,1]:
  sweep('Helix',[(x+side*.98*sin(i*pi/80),side*.98*cos(i*pi/80),3.08+i*.0332) for i in range(161)],.105,mint)
  sweep('Glass edge',[(x+side*2.29,-1.09,2.92),(x+side*2.29,-1.09,8.54)],.025,C)
 for j in range(19):
  t=(j+.5)*tau/19;u=.98*sin(t);v=.98*cos(t);z=3.08+(j+.5)*.279
  tube((x-u,-v,z),(x+u,v,z),.029,C,10)
  ball(x+1.77*cos(j*4.1),1.77*sin(j*4.1),z,.044+j%4*.033,C,10)
 done('Bubbles and links',0)
for j in range(3):
 block('Stair',20,-4.97+.64*j,.202+.378*j,5.75,.75,.42,ice,.078)
 block('Tread',20,-4.97+.64*j,.43+.378*j,5.36,.59,.095,deep,.036)
def panel(y,z,w,t,h,m):
 o=block('Control',0,0,0,w,t,h,m,.082);o.location=(20,y,z);o.rotation_euler.x=-.54
panel(-3.06,2.49,3.58,1.44,2.56,ice);panel(-3.73,2.9,3.04,.23,1.64,rub);panel(-3.87,2.98,2.71,.16,1.31,X)
panel(-3.97,3.04,1,.095,.29,W);panel(-3.97,3.04,.29,.095,1,W)
block('Terminal',20,-3.31,1.78,3.28,1.52,.9,ice,.08);block('Vent',20,-4.12,1.78,2,.12,.65,deep,.044)
for j in [-1,0,1]:block('Vent slat',20,-4.21,1.78+.16*j,1.78,.12,.066,ink,.026)
# Modular environment for the close study only
grass=mat('Spring turf','80BD21')
box(0,0,-.37,192,190,.6,grass)
for j in range(7):box(.21*(-1)**j,-5.32+j*4.83,.026,5.98,3.52,.21,ice,.08)
box(0,88,20,250,1,85,sky)
bark=mat('Clay','D37731');gold=mat('Maple','FA9D03');jade=mat('Grove','41AE28')
for i in range(25):
 x=i*6-72;y=55+5*sin(i);z=.8+5*abs(sin(.042*x))
 box(x,y,z/2,8,8,z,bark);box(x,y,z,8.2,8.2,.85,F)
 cyl(x,y,z+2,.86,5,bark,7)
 for j in range(3):box(x,y,z+4+j*1.52,7-j*1.5,6-j,2.5,gold if i%4==1 else jade,.62)
finish('Set',.06)
for i in range(-34,35):
 for j in range(-8,9):cyl(i,j,-.034,.265,.108,grass,12)
finish('Studs',.015)
for i in range(-8,9):
 block('Far rail',i*7,46,.85,7,.41,.36,ice,.08)
 block('Far rail',i*7,46,2.1,7,.41,.36,ice,.08)
 shell('Far post',i*7+3.5,46,1.31,.62,2.65,ice)
 shell('Far cap',i*7+3.5,46,2.78,.72,.55,ink,.16)
view(-.14,0,5.34,63.8,.093);cam.data.dof.aperture_fstop=.042
s.render.resolution_x=2500;s.render.resolution_y=505;s.render.resolution_percentage=100
s.render.filepath='//Research.png'
b.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'Research.blend'),compress=True)
b.ops.render.render(write_still=True)
