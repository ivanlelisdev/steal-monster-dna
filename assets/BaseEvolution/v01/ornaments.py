for x in (-31,-24,-16,-6.7,6.7):
 gate=abs(x)<8
 height=6.61 if gate else 5.74
 r=1.64 if gate else 1.26
 if n==2:
  for j in (-1,1):
   for dz in (1.35,3.84):
    shell('Peg',x+j*.84*r,-24-r,dz,.146,.23,A,.041,True)
  sweep('Creeper',[(x+r*1.12*cos(t*.17),-24-1.1*r*sin(t*.17),.61+.084*t) for t in range(60)],.129,F)
  for j in range(9):leaf(x,-24,height+.21,1.54*r*cos(j*tau/9),1.54*r*sin(j*tau/9),.24+.46*cos(j*2),.64*r,F if j%2 else P)
  done('Lobed canopy',.017)
 if n==3:
  shell('Beacon seal',x,-24,height,.74,.29,K)
  shell('Lamp lens',x,-24,height+.47,.57,.82,Y,.23)
  for j in [-1,1]:
   for z in (1,4.43 if not gate else 5.44):shell('Hex bolt',x+j*.74*r,-24-r*1.14,z,.151,.42,M,.062,True)
 if n==4:
  for z in (.52,.78,1.04):block('Radiator',x,-24-r-.51,z,1.21,.2,.115,M,.05)
 if n==5:
  for z in (1,3.54):shell('Pressure ring',x,-24,z,r*1.14,.24,G)
  shell('Valve bezel',x,-24-r,2.14,.73,.28,G,.08,True)
  shell('Valve inset',x,-24-r-.18,2.14,.59,.21,D,.06,True)
  for j in range(6):bar(x,2.14,x+.56*cos(j*pi/3),2.14+.56*sin(j*pi/3),.085,-24-r-.33,.095,G)
  done('Valve',.021)
 if n==6:
  for j in range(6):
   a=j*tau/6;gem(x+r*.9*cos(a),-24+r*.8*sin(a),height-.31,.42,1.12+.55*sin(a*3.61),I if j%2 else Q,.56*cos(a))
  done('Ice fan',.011)
  for z in (1.13,height-1.08):block('Frozen trim',x,-24-r,z,1.48*r,.38,.31,M,.073,.13)
 if n==7:
  for j in range(4):
   z=.41+j*1.12
   for side in [-1,1]:
    a=side*r
    plate([(x+a*.95,z),(x+a*.28,z+.16),(x+a*.08,z+.8),(x+a*.67,z+1.14),(x+a*1.02,z+.92)],-24-r,.49,A if j%2 else D)
  done('Basalt plates',.072)
  cyl(x,-24,height-.16,r*1.45,1.06,A,8,r*.92);done('Column crown',.073)
  sweep('Fissure',[(x+a*r,-24-r-.25,z) for a,z in [(-.29,.4),(.32,1.31),(.04,1.98),(-.28,2.38),(.29,3.27),(.12,3.51),(.55,4.64)]],.053,R)
 if n in (8,9):
  for j in [-1,1]:
   block('Jacket',x+j*.78*r,-24-r,2.63,.34,.31,3.52,D,.11,.14)
   for z in (1.26,3.87):shell('Rivet',x+j*.78*r,-24-r-.17,z,.1,.15,M,.025,True)
  if n==9:
   for j in range(2):
    sweep('Arc',[(x+(-1)**j*t*.28,-24.34,height+1.81+.21*sin(t*4)+.06*t) for t in range(8)],.039,Q)
 if n in (10,11,12):
  for z in (.74,1.08,height-.89):block('Gilded course',x,-24,z,r*2.36,2.16*r,.137,G,.044)
  if n==10:
   for j in (-1,1):
    sweep('Armillary',[(x+r*1.56*cos(t*pi/24),-24+1.42*r*sin(t*pi/24),height+.76+j*r*.78*cos(t*pi/24)) for t in range(49)],.063,G)
  if n==11:
   for j in (-1,1):
    for k in range(3):
     z=1.24+k*1.04
     sweep('Wing inlay',[(x+j*r*(.29+t*.067),-24-r-.17,z+.009*t*t) for t in range(11)],.057,G)
  if n==12:
   for side in (-1,1):
    sweep('Claw',[(x+side*r*t,-24-r-.07,z) for t,z in [(.6,.64),(.71,2.19),(.61,3.39),(1,4.63)]],.116,G)
   if gate:
    for j in range(3):
     gem(x+(1 if x>0 else -1)*1.06,-25,6+j*.83,.44,1.91,G if j==2 else A,1.33*(1 if x>0 else -1))
    done('Dragon mane',.038)
if n==5:
 shell('Surf roundel',0,-25.56,9.41,1.44,.47,G,.093,True)
 shell('Surf enamel',0,-25.83,9.41,1.28,.21,A,.05,True)
 sweep('Crest',[(t*.107,-26.06,9.41+.31*sin(t*.35)) for t in range(-9,10)],.12,Q)
if n==3:
 for j in range(8):bar(0,9.28,1.04*cos(j*pi/4),9.28+1.04*sin(j*pi/4),.36,-25.93,.13,G)
 done('Gear',.04)
 shell('Hub',0,-26,9.28,.8,.16,G,.03,True);shell('Key',0,-26.13,9.28,.36,.18,K,.05,True)
for a in (-1,1):
 if n in (2,5,8,9,12):
  x=20+8.52*a
  for j in (2.12,3.69):shell('Socket',x,-24,j,.53,.33,G if n==5 else D)
  pipe(x,-24,4,-a,2.71,.38,G if n==5 else F if n==2 else D)
  if n==2:
   for j in range(7):leaf(x,-24,4.47,1.4*cos(j*tau/7),1.42*sin(j*tau/7),-.83,.52,F if j%2 else P)
   done('Shrub',.015)
 for j in range(3):block('Inset',20+a*6.56,-28.26,.54+.22*j,2.14,.21,.114,L if j==1 else D,.041)
