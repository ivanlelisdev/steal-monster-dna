import bpy as b,bmesh,math,sys
from pathlib import Path
from mathutils import Vector as V,Quaternion
from math import sin,cos,pi
assert b.app.background
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene;sc.unit_settings.system='METRIC'
out=Path(__file__).parent.resolve()
S=.293
palette={}
def paint(n,h,r=.63,e=0):
 m=b.data.materials.new(n);m.use_nodes=True
 col=tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=col
 nt=m.node_tree;add=nt.nodes.new;l=nt.links.new;p=nt.nodes['Principled BSDF']
 p.inputs['Base Color'].default_value=col;p.inputs['Roughness'].default_value=r
 if e:p.inputs['Emission Color'].default_value=col;p.inputs['Emission Strength'].default_value=e
 if r>.3:
  v=add('ShaderNodeTexCoord');v.location=(-980,0)
  a=add('ShaderNodeVectorMath');a.operation='MULTIPLY';a.inputs[1].default_value=(.38,1,1.55) if r>.5 else (1,1,1);a.location=(-790,0)
  l(v.outputs['Object'],a.inputs[0])
  noise=add('ShaderNodeTexNoise');noise.location=(-590,0);noise.inputs['Scale'].default_value=112;noise.inputs['Detail'].default_value=3;l(a.outputs[0],noise.inputs[0])
  bump=add('ShaderNodeBump');bump.location=(-230,-160);bump.inputs['Strength'].default_value=.038;bump.inputs['Distance'].default_value= .0012 if r>.5 else .0018
  l(noise.outputs[0],bump.inputs['Height']);l(bump.outputs[0],p.inputs['Normal'])
  mix=add('ShaderNodeValToRGB');mix.location=(-325,390)
  for i,f in enumerate([.74,1.07]):mix.color_ramp.elements[i].color=tuple(c*f for c in col[:3])+(1,)
  l(noise.outputs[0],mix.inputs[0]);l(mix.outputs[0],p.inputs['Base Color'])
  rng=add('ShaderNodeMapRange');rng.location=(-300,110);rng.inputs[3].default_value=r-.14;rng.inputs[4].default_value=r+.14;l(noise.outputs[0],rng.inputs[0]);l(rng.outputs[0],p.inputs['Roughness'])
 return m
bones={};meshes=[]
def bone(n,a,c,parent=None):bones[n]=(V(a)*S,V(c)*S,parent);return n
def blend(a,c,t):return {a:1-t,c:t}
def loft(n,rows,m,weights,bev=.036):
 N=len(rows[0]);L=len(rows);assert len(weights)==L
 fs=[tuple(range(N)),tuple(range((L-1)*N,L*N))]
 for i in range(L-1):
  for j in range(N):
   q=i*N+j;r=i*N+(j+1)%N;fs.append((q,r,r+N,q+N))
 if n.startswith('Frostfire sail'):
  fs=fs[2:]+[(base+j,base+j+1,base+N-2-j,base+N-1-j) for base in [0,(L-1)*N] for j in range(N//2-1)]
 me=b.data.meshes.new(n);me.from_pydata([V(p)*S for row in rows for p in row],[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free()
 o=b.data.objects.new(n,me);sc.collection.objects.link(o);meshes.append(o);me.materials.append(m)
 for i,w in enumerate(weights):
  if isinstance(w,str):w={w:1}
  assert abs(sum(w.values())-1)<.0001
  for key,val in w.items():
   g=o.vertex_groups.get(key) or o.vertex_groups.new(name=key);g.add(list(range(i*N,(i+1)*N)),val,'REPLACE')
 if bev:
  mod=o.modifiers.new('Rolled edges','BEVEL');mod.width=S*bev;mod.segments=2;mod.angle_limit=.38;mod.harden_normals=True
  o.modifiers.new('Plane normals','WEIGHTED_NORMAL').keep_sharp=True
 return o
def ring(N=12,p=.82):
 def f(x):return math.copysign(abs(x)**p,x)
 return [(f(cos((i+.5)*2*pi/N)),f(sin((i+.5)*2*pi/N))) for i in range(N)]
def profile(n,m,w,seq,z=False,shape=ring(),be=.04):
 return loft(n,[[ (x+a*u,y+c*v,h) if z else (x,y+a*u,h+c*v) for u,v in shape] for x,y,h,a,c in seq],m,w if isinstance(w,list) else [w]*len(seq),be)

def path(n,m,w,seq,be=.028,N=10):
 rows=[]
 for i,(x,y,z,r) in enumerate(seq):
  u=(V(seq[min(i+1,len(seq)-1)][:3])-V(seq[max(0,i-1)][:3])).normalized()
  v=u.cross(V((0,1,0)) if abs(u.y)<.85 else V((1,0,0))).normalized()
  if i and v.dot(last)<0:v=-v
  if i:v=(last-u*last.dot(u)).normalized()
  last=v
  rows.append([V((x,y,z))+r*(v*a+u.cross(v)*d) for a,d in ring(N,.89)])
 return loft(n,rows,m,w if isinstance(w,list) else [w]*len(seq),be)


def panel(n,m,w,verts,y,d,be=.025):
 return loft(n,[[(x,h,z) for x,z in verts] for h in [y,d]],m,[w,w],be)
def disc(n,m,w,x,y,z,r,d,N=10):
 return panel(n,m,w,[(x+r*a,z+r*c) for a,c in ring(N,1)],y,d,.013)
def rect(x,z,w,h,k=0):
 return [(x+a*w+k*c,z+h*c) for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
root=bone('Root',(0,0,0),(0,0,.4))
snow,fur,shade,blue,deep,sky,gem,ink,ivory,gum,pink,light=[paint(*x) for x in [('Snow','F6F7FF'),('Rime','BDD2F3'),('Shadows','758BB6'),('Glacial blue','2551A0',.44),('Indigo','153476'),('Frost','62DBFF',.36),('Aurora','27E6FF',.22,.65),('Night','101329',.24),('Saber','FFE6C7',.36,.169),('Palate','581129'),('Tongue','FF444F',.41,.18),('Glint','FFFFFF',.19,.6)]]
body=bone('Spine',(-1,0,1.54),(.68,0,1.85),root)
neck=bone('Neck',(.68,0,1.85),(1.49,0,2.62),body)
head=bone('Head',(1.49,0,2.62),(2.62,0,2.79),neck)
jaw=bone('Jaw',(1.83,0,2.559),(2.735,0,2.57),head)
def tuft(n,m,k,a,c,w,d,normal=(0,0,1)):
 a=V(a);v=V(c)-a;u=v.cross(V(normal)).normalized();h=u.cross(v.normalized())
 return loft(n,[[a+v*t+u*x*w*r+h*d*(z*r+.32*sin(pi*t)) for x,z in [(1,0),(.68,.61),(0,1),(-.71,.6),(-1,0),(-.54,-.59),(.47,-.58)]] for t,r in [(0,.64),(.32,1),(.65,.69),(.975,.126),(1,.033)]],m,[k]*5,.019)
def band(o,m,segments,N):
 o.data.materials.append(m)
 for i,p in enumerate(o.data.polygons):
  if i>=2 and (i-2)//N in segments:p.material_index=len(o.data.materials)-1
barrel=profile('Torso',deep,body,[(x,0,z,w,h) for x,z,w,h in [(-1.69,1.67,.4,.49),(-1.46,1.71,.527,.63),(-.969,1.744,.621,.726),(-.807,1.78,.59,.72),(-.39,1.81,.57,.729),(-.19,1.824,.59,.76),(.14,1.86,.66,.834),(.29,1.87,.708,.867),(.91,1.875,.764,.94),(1.285,1.926,.639,.744),(1.49,2,.392,.403)]],shape=ring(16,.96))
band(barrel,gem,[2,4,6],16)
for v in barrel.data.vertices:
 h=v.co.z/S;v.co.x+=S*(.197*(h-2)-.61*max(0,h-1.81)*(1-abs(v.co.y/S)*1.5));v.co.z-=S*max(0,-v.co.x/S)*.13
for face in barrel.data.polygons:
 if face.center.z<1.65*S:face.material_index=0
path('Mantle',blue,[body,blend(body,neck,.48),neck,neck],[(.55,0,1.866,.681),(.977,0,2.21,.799),(1.377,0,2.49,.736),(1.684,0,2.634,.663)],.047,14)
profile('Cranium',snow,head,[(1.092,0,2.69,.463,.525),(1.43,0,2.746,.771,.744),(1.862,0,2.776,.829,.733),(2.19,0,2.782,.713,.624),(2.489,0,2.806,.477,.414),(2.65,0,2.817,.275,.226)],shape=ring(16,.88))
for v in meshes[-1].data.vertices:
 x,y,z=v.co/S
 if x>1.8 and z<2.54:
  v.co.z=S*max(z,2.54-max(0,2.2-x)*.65)
tuft('Forelock',snow,head,(2.534,0,3.209),(1.734,0,3.944),.198,.19)
tuft('Crown crystal',sky,head,(2.357,0,3.211),(1.043,0,4.294),.306,.297)
tuft('Diamond glint',gem,head,(2.153,0,3.407),(1.175,0,4.233),.075,.108)
for j in range(3):
 tuft('Nuchal fan',snow,neck,(1.514-.243*j,0,3.414-.195*j),(.226-.202*j,0,3.806-.347*j),.367,.294)

tail=body
chain=[]
for j,(a,c) in enumerate(zip([(-1.33,1.783),(-2.28,1.14),(-2.21,1.95)],[(-2.28,1.14),(-2.21,1.95),(-1.48,2.23)])):
 tail=bone(['Tail','TailMid','TailTip'][j],(a[0],0,a[1]),(c[0],0,c[1]),tail);chain.append(tail)
a,c,e=chain
plume=path('Ringtail',deep,[a,a,a,blend(a,c,.55),c,c,c,blend(c,e,.65),e,e,e,e],[(-1.32,0,1.63,.196),(-1.77,-.16,1.26,.202),(-2.031,-.36,1.13,.204),(-2.28,-.51,1.14,.205),(-2.461,-.58,1.287,.217),(-2.496,-.61,1.519,.214),(-2.43,-.644,1.747,.204),(-2.212,-.676,1.952,.199),(-2.05,-.688,2.061,.194),(-1.767,-.679,2.149,.187),(-1.592,-.657,2.182,.122),(-1.482,-.624,2.23,.023)],.019,10)
band(plume,gem,[2,4,7],10)
for v in plume.data.vertices:
 k=v.index//10
 v.co.x-=S*[0,.218,.394,.521,.673,.692,.649,.572,.441,.338,.31,.263][k]
 v.co.z-=S*[0,.19,.32,.388,.336,.307,.236,.16,.126,.135,.15,.167][k]
for n in chain:
 for v in bones[n][:2]:
  if v.x< -1.5*S:v.x-=S*.54;v.z-=.176*S
for s,l in [(-1,'.R'),(1,'.L')]:
 ear=bone('Ear'+l,(1.657,s*.562,3.125),(1.054,s*.926,3.575),head)
 tuft('Ear',fur,ear,(1.791,s*.49,3.114),(.885,s*1.013,3.494),.331,.23,(.4,s,.12))
 tuft('Inner ear',shade,ear,(1.854,s*.724,3.19),(1.136,s*1.044,3.424),.142,.111,(.4,s,.12))
 tuft('Temple stripe',snow,head,(2.295,s*.642,2.698),(1.42,s*.86,2.957),.15,.141,(0,s,0))
 tuft('Whisker sweep',snow,head,(2.006,s*.753,2.672),(1.068,s*1.162,2.553),.163,.196,(0,s,0))
 tuft('Jowl',fur,head,(1.918,s*.589,2.625),(1.669,s*.947,1.883),.243,.224,(0,s,0))
 tuft('Ruff',snow,neck,(1.864,s*.437,2.564),(1.465,s*.786,1.992),.318,.222,(1,s,.1))
 tuft('Bib',snow,neck,(1.87,s*.185,2.485),(1.729,s*.209,1.952),.221,.186,(1,0,0))
 tuft('Nape',sky,neck,(1.31,s*.4,2.927),(.416,s*.534,3.257),.238,.16)
 def lens(n,m,y,z,w,h,dep,outline=ring(16,1)):
  rows=[]
  for off,k in [(dep-.061,.85),(dep,1),(dep+.016,.91)]:
   row=[]
   for u,v in outline:
    r=y+u*w*k
    row.append((2.508-.689*(r-.449)+off,s*r,z+.109+v*h*k))
   rows.append(row)
  return loft(n,rows,m,[head]*3,.009)
 shape=[(-1,-.21),(-.58,.02),(.24,.58),(.975,1),(.98,.26),(.818,-.46),(.383,-.92),(-.098,-1),(-.58,-.794),(-.878,-.494)]
 lens('Eye surround',shade,.449,3.009,.256,.185,.003,shape)
 lens('Orbit',ink,.449,3.007,.245,.169,.027,shape)
 lens('Iris',gem,.434,2.974,.123,.105,.054)
 lens('Pupil',ink,.412,3.018,.075,.078,.074)
 lens('Light',light,.464,3.014,.029,.035,.099)
 lens('Glacier spark',light,.403,2.896,.014,.018,.096)
 # Raised sweeping brow, underside follows the eye opening.
 rows=[]
 for x,y,z,h,r in [(2.729,.119,3.005,.064,.067),(2.755,.183,3.032,.097,.103),(2.65,.327,3.124,.132,.134),(2.474,.563,3.244,.145,.154),(2.139,.821,3.421,.116,.12),(1.825,.963,3.536,.013,.016)]:
  rows.append([(x+r*a,s*(y+.044*c),z+.136+h*c) for a,c in ring(10,.81)])
 loft('Glacial brow'+l,rows,snow,[head]*len(rows),.015)
 tuft('Blaze',snow,head,(2.634,s*.118,3.165),(1.512,s*.655,3.898),.212,.179,(.9,s*.36,.8))
 profile('Whisker pad',snow,head,[(2.153,s*.23,2.692,.361,.203),(2.412,s*.254,2.695,.35,.223),(2.674,s*.229,2.71,.332,.225),(2.851,s*.194,2.69,.247,.17),(2.918,s*.136,2.693,.133,.135)],be=.022)
 saber=profile('Saber',ivory,head,[(x,s*y,z,w,d) for x,y,z,w,d in [(2.467,.385,2.637,.12,.081),(2.524,.437,2.521,.169,.122),(2.546,.45,2.337,.196,.143),(2.51,.453,2.089,.18,.127),(2.448,.465,1.841,.145,.104),(2.351,.427,1.615,.097,.072),(2.267,.359,1.452,.047,.036),(2.205,.301,1.391,.012,.011)]],True,ring(12,.93),.012)
 for f in saber.data.polygons:f.use_smooth=len(f.vertices)==4
 path('Incisor',ivory,head,[(2.725,s*.093,2.638,.065),(2.739,s*.093,2.446,.014)],.006)
profile('Nasal bridge',snow,head,[(2.135,0,2.915,.397,.27),(2.55,0,2.914,.328,.184),(2.811,0,2.862,.205,.128)])
profile('Nose',ink,head,[(2.684,0,2.887,.204,.136),(2.886,0,2.85,.254,.143),(2.976,0,2.857,.197,.115)],shape=[(-1,.61),(-.71,.96),(.71,.96),(1,.61),(.93,.29),(.18,-1),(-.18,-1),(-.93,.29)],be=.029)
profile('Palate',gum,head,[(1.935,0,2.399,.269,.121),(2.32,0,2.489,.314,.094),(2.701,0,2.541,.275,.05),(2.805,0,2.587,.161,.038)])
profile('Oral lining',gum,[head,blend(head,jaw,.38),blend(head,jaw,.72),jaw],[(2.341,0,2.591,.242,.282),(2.365,0,2.493,.229,.277),(2.37,0,2.434,.219,.258),(2.363,0,2.377,.181,.227)],True,be=.016)
profile('Throat',gum,[head,blend(head,jaw,.5),jaw],[(2.19,0,2.646,.22,.36),(2.186,0,2.459,.219,.335),(2.162,0,2.33,.172,.29)],True)
profile('Chin',snow,jaw,[(1.922,0,2.379,.332,.194),(2.22,0,2.342,.361,.18),(2.506,0,2.389,.294,.145),(2.718,0,2.449,.243,.132),(2.785,0,2.483,.125,.091)],be=.025)
profile('Gums',gum,jaw,[(2.12,0,2.482,.32,.073),(2.556,0,2.499,.287,.064),(2.763,0,2.534,.191,.042)])
profile('Tongue',pink,jaw,[(2.112,0,2.507,.169,.062),(2.372,0,2.573,.228,.082),(2.593,0,2.599,.206,.098),(2.718,0,2.558,.142,.056)])
for s,l in [(-1,'.R'),(1,'.L')]:
 for rear in (False,True):
  name=('Rear' if rear else 'Front')+l
  x=-1.132 if rear else .89
  y=s*.562
  up=bone('Upper'+name,(x,y,1.893),(x+(.263 if rear else -.291),y,1.103),body)
  low=bone('Lower'+name,bones[up][1]/S,(x+(-.247 if rear else .11),y,.339),up)
  px=x+(-.247 if rear else .11)
  foot=bone('Foot'+name,(px,y,.339),(px+.416,y,.16),low)
  if rear:
   profile('Haunch',fur,up,[(-1.138,y,2.333,.238,.152),(-1.193,y,2.024,.487,.338),(-1.106,y,1.56,.571,.423),(-.937,y,1.182,.482,.389),(-.89,y,1.018,.276,.266),(-.91,y,.967,.142,.15)],True,ring(12,.96))
   meshes[-1].data.materials[0]=deep
   # Swept nacre spiral set into the outer haunch.
   curve=[(-1.57,1.97,.017),(-1.573,1.603,.097),(-1.428,1.342,.203),(-1.201,1.223,.254),(-.938,1.281,.248),(-.751,1.496,.185),(-.716,1.759,.155),(-.82,1.956,.133),(-1.01,2.012,.115),(-1.161,1.921,.096),(-1.206,1.781,.072),(-1.132,1.661,.041),(-1.064,1.643,.009)]
   rs=[]
   for k,(x,z,r) in enumerate(curve):
    a=curve[max(0,k-1)];c=curve[min(len(curve)-1,k+1)]
    u=V((a[1]-c[1],0,c[0]-a[0])).normalized()
    cy=.991-.43*(x+1.105)**2-.58*(z-1.576)**2
    rs.append([V((x,s*(cy+v*.124),z))+u*r*h for h,v in [(1,0),(.78,.67),(.14,1),(-.64,.79),(-1,.3),(-.87,-.88),(.74,-.85)]])
   curl=loft('Glacier spiral'+l,rs,snow,[up]*len(rs),.013)
   for f in curl.data.polygons:f.use_smooth=len(f.vertices)==4
   for mod in list(curl.modifiers):curl.modifiers.remove(mod)
   path('Hock',deep,[blend(up,low,.45),low,low,low,blend(low,foot,.32)],[(-.92,y,1.176,.286),(-1.21,y,.969,.298),(-1.501,y,.806,.242),(-1.472,y,.571,.213),(px,y,.27,.234)],.028,12)
  else:
   profile('Shoulder',deep,up,[(.923,y,2.38,.187,.156),(.907,y,2.244,.384,.305),(.846,y,1.919,.458,.393),(.78,y,1.616,.431,.372),(.68,y,1.416,.388,.34),(.602,y,1.132,.315,.298),(.611,y,1.016,.203,.194)],True,ring(12,.886))
   band(meshes[-1],snow,[3,4,5],12)
   sh=meshes[-1]
   rows=[]
   for q in [1.41,1.72]:
    row=[]
    for k in range(12):
     a=sh.data.vertices[12+k].co/S;b0=sh.data.vertices[24+k].co/S
     v=a.lerp(b0,q-1)
     r=(v.x-.857)/.44
     v.z+=.068-.205*r*r-.075*r
     v.x=.845+(v.x-.845)*1.068
     v.y=y+(v.y-y)*1.113
     row.append(v)
    rows.append(row)
   loft('Shoulder arc',rows,gem,[up]*2,.009)
   path('Forearm',snow,[blend(up,low,.5),low,low,blend(low,foot,.25)],[(.592,y,1.21,.302),(.684,y,.963,.371),(.915,y,.616,.304),(px,y,.309,.311)],.039,12)
  w=.91 if rear else 1.18
  profile('Paw',fur if rear else snow,foot,[(px,y,.507,.212,.238*w),(px+.069,y,.393,.339,.371*w),(px+.077,y,.183,.386,.401*w),(px+.064,y,.053,.314,.337*w)],True,be=.031)
  for j in [-1,0,1]:
   tx=px+(.372-.073*abs(j))*w;ty=y+j*.246*w
   profile('Toe',snow,foot,[(tx-.164,ty,.473,.162,.113*w),(tx-.024,ty,.382,.241,.157*w),(tx+.022,ty,.135,.246,.149*w),(tx+.027,ty,.036,.196,.126*w),(tx+.019,ty,0,.135,.091*w)],True,be=.021)
   if rear:
    profile('Heel pad',blue,foot,[(tx-.022,ty,.001,.139,.096),(tx-.022,ty,.035,.192,.12),(tx-.022,ty,.089,.221,.131),(tx-.022,ty,.128,.188,.115)],True,be=.012)
   claw=profile('Crystal toe',sky,foot,[(tx+.062,ty,.212,.137*w,.209),(tx+.135,ty,.183,.161*w,.193),(tx+.213,ty,.156,.148*w,.162),(tx+.261,ty,.133,.111*w,.136),(tx+.285,ty,.109,.062*w,.105)],shape=ring(10,.958),be=.009)
   band(claw,gem,[2,3],10);claw.data.polygons[1].material_index=1
   path('Paw flare',light,foot,[(tx+.122,ty+.017,.369,.006),(tx+.207,ty-.022,.3,.02),(tx+.257,ty-.039,.234,.019),(tx+.291,ty-.042,.148,.013),(tx+.286,ty-.037,.077,.004)],.003,5)
paints=[paint('Aurora %02d'%k,h,.36,.24+.04*k) for k,h in enumerate('0A2868 0B378E 0746AB 0759C6 0068E3 0077E9 0088F2 0099FF 00AAFF 00BCFF 08CDFF 16DAFF 2AE6FF 4FEFFF 6CF9FF 98FFFF'.split())]
navy=paint('Midnight','102957',.42)
sail=paint('Frostfire', '1CB9FF',.27,.99)
nt=sail.node_tree
attr=nt.nodes.new('ShaderNodeAttribute');attr.attribute_name='Ice'
for sock in ['Base Color','Emission Color']:nt.links.new(attr.outputs[0],nt.nodes['Principled BSDF'].inputs[sock])
for s,l in [(-1,'.R'),(1,'.L')]:
 def pt(x,y,z):return V((x,y*s,z))
 shoulder=pt(.44,.37,2.33);el=pt(-.265,.71,3.129);wrist=pt(.29,1.282,4.89)
 armwing=bone('Wing'+l,shoulder,el,body)
 wristbone=bone('Carpal'+l,el,wrist,armwing)
 fan=bone('Fan'+l,wrist,pt(-2.29,2.74,2.22),wristbone)
 path('Alula'+l,navy,[armwing,armwing,blend(armwing,wristbone,.5),wristbone,wristbone,wristbone],[(*shoulder,.235),(*pt(-.06,.66,2.71),.186),(*el,.168),(*pt(-.119,1.073,3.86),.126),(*pt(.114,1.214,4.53),.115),(*wrist,.135)])
 path('Wing hook'+l,deep,fan,[(*pt(-.291,1.704,5.135),.029),(*pt(.13,1.414,5.054),.185),(*wrist,.225),(*pt(.493,1.195,5.032),.151),(*pt(.624,.827,4.943),.092),(*pt(.762,.562,4.791),.012)])
 tips=[pt(-.265,.71,3.129),pt(-1.297,1.85,2.632),pt(-2.218,2.83,2.262),pt(-2.012,3.684,3.378)]
 bends=[pt(-.106,.078,.015),pt(-.19,.05,.43),pt(-.37,.22,.589),pt(.036,.466,.585)]
 def rib(i,t):return wrist.lerp(tips[i],t)+sin(t*pi)*bends[i]
 tuft('Carpal blade',blue,fan,pt(.342,1.324,4.979),pt(-.221,1.835,5.122),.18,.127,(0,s,1))
 for i in range(1,4):
  path('Spar'+l,navy,fan,[(*rib(i,k/10),(.093 if i==3 else .065)*(1-(k/10)**2*.96)) for k in range(11)],.008,8)
 for i in range(3):
  def surf(t,u):
   p=rib(i,t).lerp(rib(i+1,t),u)
   p.z+=sin(pi*u)*(.38*t**3+.06*t)
   p.x-=.092*sin(pi*u)*sin(t*pi)
   return p
  def wt(t,u):
   if i:return fan
   a=1-u
   return {fan:u,wristbone:a*(1-t**7*.5),armwing:a*t**7*.5}
  rows=[];weights=[]
  for k in range(17):
   t=.041+.959*k/16
   rows.append([surf(t,j/10)+V((d*.012,d*s*.014,0)) for d in (1,-1) for j in (range(11) if d==1 else range(10,-1,-1))])
   weights.append(fan)
  o=loft('Frostfire sail'+l,rows,paints[0],weights,0)
  o.data.materials[0]=sail
  ca=o.data.color_attributes.new(name='Ice',type='FLOAT_COLOR',domain='POINT')
  for v in o.data.vertices:
   u=min(v.index%22,21-v.index%22)/10
   ix=max(0,min(15,round((v.index//22)*.89+1.7*sin(pi*u))))
   ca.data[v.index].color=paints[ix].diffuse_color
  for f in o.data.polygons:f.use_smooth=True
  if not i:
   for v in o.data.vertices:
    u=min(v.index%22,21-v.index%22)/10
    for name,val in wt(.041+.959*(v.index//22)/16,u).items():
     g=o.vertex_groups.get(name) or o.vertex_groups.new(name=name);g.add([v.index],val,'REPLACE')
  for j,seq in enumerate([[(.25,.32),(.44,.48),(.55,.46),(.67,.57),(.73,.51),(.88,.64),(.98,.62)],[(.55,.46),(.63,.26),(.74,.18),(.8,.04)],[(.67,.57),(.74,.79),(.87,.86)]]):
   path('Frostfire vein'+l,light,[wt(t,u) for t,u in seq],[(*surf(t,u),.006 if k in (0,len(seq)-1) else .021 if not j else .016) for k,(t,u) in enumerate(seq)],0,6)
 for j in range(3):
  tuft('Crown sweep',snow,head,(1.94-j*.17,.49*s,3.18-j*.18),(-.062-j*.128,(.957+j*.083)*s,3.936-j*.339),.246,.213,(0,s,.6))
 tuft('Ice mantle',snow,head,(1.63,.693*s,2.892),(.22,s*.954,2.34),.207,.156,(0,s,0))
 tuft('Ice mantle lower',snow,head,(1.69,.66*s,2.699),(.862,s*1.071,2.141),.197,.185,(0,s,0))
 tuft('Crown fan',snow,head,(1.795,s*.43,3.152),(.937,s*1.267,3.809),.226,.192,(1,s,.5))
 tuft('Jaw fan',snow,head,(1.876,s*.581,2.542),(1.335,s*1.215,2.019),.233,.193,(1,s,.3))
 tuft('Cheek blade',snow,head,(2.103,s*.504,3.012),(1.14,s*1.488,3.125),.256,.224,(1,s,.36))
 tuft('Cheek fan',snow,head,(2.114,s*.559,2.784),(1.046,s*1.498,2.47),.239,.216,(1,s,.3))
 tuft('Blade',snow,head,(1.99,.667*s,2.71),(1.221,s*1.082,1.814),.219,.223,(0,s,0))
 tuft('Brow ice',snow,head,(2.286,.586*s,3.242),(1.026,1.105*s,3.743),.244,.203,(.48,s,.35))
 tuft('Ridge',fur,head,(2.12,s*.27,3.334),(1.105,s*.754,4.026),.187,.133)
 low='LowerFront'+l
 path('Vambrace',deep,low,[(.705,s*.562,1.107,.368),(.791,s*.562,.83,.436),(.929,s*.562,.594,.457)],.026,12)
 path('Luminous cuff',gem,low,[(.839,s*.562,.756,.462),(.886,s*.562,.669,.472)],.012,12)
 tuft('Guard crest',blue,low,(1.218,.813*s,.643),(1.044,.993*s,1.305),.282,.204,(.7,s,.2))
 tuft('Inlay',gem,low,(1.298,.918*s,.71),(1.238,1.058*s,1.087),.075,.084,(.7,s,.2))
 for j in range(3):
  tuft('Dorsal',blue,body,(.433-.195*j,.189*s,2.591-.092*j),(-.33-.16*j,.41*s,2.98-.179*j),.163,.14)


for o in meshes:
 key=o.vertex_groups[0].name
 if 'Front.' in key or 'Rear.' in key:
  side=1 if key.endswith('.L') else -1
  for v in o.data.vertices:
   x,y,z=v.co/S
   if 'Front' in key:
    if key.startswith('Upper'):
     v.co.x+=(x-.8)*.205*S
     v.co.y+=(y-side*.56)*.25*S
    if key.startswith('Foot'):
     v.co.z*=1.15;v.co.x-=(x-1)*.172*S
     v.co.y+=(y-side*.562)*.135*S
    if key.startswith('Upper'):
     v.co.z+=.115*S*max(0,min(1,(z-1.38)*2.1))
    if key.startswith('Lower') and o.name.startswith(('Guard crest','Inlay','Vambrace','Luminous')):
     v.co.z-=.039*S
     v.co.x+=.053*S
    if o.name.startswith('Vambrace') or o.name.startswith('Luminous'):
     v.co.y+=(y-side*.56)*.14*S
     v.co.z+=(z-.55)*.24*S
   v.co.y+=side*S*(.13+.163*max(0,1-z/1.94))
   if 'Rear' in key:
    v.co.x-=.189*S
    if key.startswith('Foot'):v.co.y+=(y-side*.562)*.187*S;v.co.z*=1.365
    v.co.z*=.877
   elif o.name.startswith(('Guard crest','Inlay')):
    v.co.y-=side*.06*S
for n,(a,c,p) in list(bones.items()):
 if 'Front.' in n or 'Rear.' in n:
  for v in [a,c]:
   v.y+=(1 if n.endswith('.L') else -1)*S*(.13+.163*max(0,1-v.z/S/1.94))
   if 'Rear' in n:v.x-=.17*S;v.z*=.877
for o in meshes:
 key=o.vertex_groups[0].name
 if key.startswith('FootFront'):
  pivot=bones[key][0].copy();pivot.z=0
  for v in o.data.vertices:v.co=pivot+1.085*(v.co-pivot)
arm=b.data.armatures.new('Frostbite locomotion');rig=b.data.objects.new('Frostbite',arm);sc.collection.objects.link(rig)
b.context.view_layer.objects.active=rig;rig.select_set(True);b.ops.object.mode_set(mode='EDIT')
for n,(a,c,parent) in bones.items():
 eb=arm.edit_bones.new(n);eb.head=a;eb.tail=c
 if parent:eb.parent=arm.edit_bones[parent]
b.ops.object.mode_set(mode='OBJECT')
arm.display_type='OCTAHEDRAL';rig.show_in_front=True
for o in meshes:
 if o.name.startswith(('Haunch','Shoulder','Torso','Ringtail','Crystal toe','Cranium','Paw','Chin','Saber','Whisker pad','Wing hook','Toe','Ruff','Alula','Vambrace','Hock','Forearm')):
  for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
  for mod in list(o.modifiers):
   if mod.type=='WEIGHTED_NORMAL':o.modifiers.remove(mod)
 o.parent=rig;o.modifiers.new('Glide','ARMATURE').object=rig
rig['species']='Frostbite';rig['Jaw Open']=0.;rig.id_properties_ui('Jaw Open').update(min=0.,max=1.)
pb=rig.pose.bones
axis=arm.bones[jaw].matrix_local.to_3x3().inverted()@V((0,1,0))
pb[jaw].rotation_mode='AXIS_ANGLE';pb[jaw].rotation_axis_angle=(0,*axis)
d=pb[jaw].driver_add('rotation_axis_angle',0).driver;v=d.variables.new();v.name='opening';v.targets[0].id=rig;v.targets[0].data_path='["Jaw Open"]';d.expression='opening*0.782'
sc.render.fps=30;sc.frame_end=121
def rot(n,angle,f,axis=(0,1,0)):
 p=pb[n];p.rotation_quaternion=Quaternion(p.bone.matrix_local.to_3x3().inverted()@V(axis),math.radians(angle));p.keyframe_insert('rotation_quaternion',frame=f)
for f,label,gape,nod in [(1,'Rest',0,0),(12,'Brace',.12,9),(25,'Pounce',.68,-4),(34,'Bite',1,5),(42,'Recoil',.22,-9),(51,'Greet',.09,-7),(61,'Settle',0,0),(71,'Step',0,1),(81,'Pass',0,0),(91,'Step B',0,1),(101,'Pass B',0,0),(111,'Watch',0,-2),(121,'Rest',0,0)]:
 sc.timeline_markers.new(label,frame=f)
 rig['Jaw Open']=gape;rig.keyframe_insert('["Jaw Open"]',frame=f)
 rot(head,nod*.63+3 if f==25 else (-2 if f==34 else nod*.63),f);rot(neck,nod*.37,f)
 for j,n in enumerate(chain):rot(n,13*sin((f-1)*pi/30)*(1-j*.23),f,(0,0,1))
 for s,l in [(-1,'.R'),(1,'.L')]:
  rot('Ear'+l,s*nod,f,(0,0,1))
  rot('Wing'+l,s*({12:-9,25:12,34:0,42:-13,51:6}.get(f,0)),f,(1,0,0))
  rot('Carpal'+l,s*({12:-9,25:9,42:-7}.get(f,0)),f,(0,0,1))
  rot('Fan'+l,s*({12:-9,25:12,42:-17}.get(f,0)),f,(1,0,0))
  if f==34 and s>0:rot('Wing'+l,-31,f,(0,0,1))
  for rear in [True,False]:
   n=('Rear' if rear else 'Front')+l
   swing=s*(1 if rear else -1)*(1 if f==71 else -1 if f==91 else 0)
   v=15 if rear else 1
   angles=(v+13*swing,-24*swing,-v+11*swing)
   if f==34:angles=(33,-14,-19) if rear else (12,-32,20)
   if f==34 and s>0:angles=(3,0,-3) if rear else (-14,-15,29)
   if f==25:
    angles=((29,16,77) if s<0 else (-7,39,78)) if rear else ((11,-77,95) if s<0 else (-43,10,64))
   for tag,v in zip(['Upper','Lower','Foot'],angles):rot(tag+n,v,f)
for curve in rig.animation_data.action.fcurves:
 for key in curve.keyframe_points:key.interpolation='LINEAR'
sc.frame_set(1)
graph=b.context.evaluated_depsgraph_get()
feet=[o for o in meshes if o.name.startswith(('Paw','Toe','Claw'))]
for f in [1,12,34,42,51,61,71,81,91,101,111,121]:
 sc.frame_set(f)
 for side in ['.L','.R']:
  for tag in ['Front','Rear']:
   n=tag+side
   upper=pb['Upper'+n]
   upper.location=(0,0,0)
   b.context.view_layer.update()
   z=min(v.co.z for o in feet if o.vertex_groups[0].name=='Foot'+n for v in o.evaluated_get(graph).data.vertices)
   lift=.043 if (f==81 and n in ('Front.L','Rear.R')) or (f==101 and n in ('Front.R','Rear.L')) else 0.
   upper.location=upper.bone.matrix_local.to_3x3().inverted()@V((0,0,lift-z))
   upper.keyframe_insert('location',frame=f)
heights=[]
for f in range(1,122):
 sc.frame_set(f)
 z=min(v.co.z for o in feet for v in o.evaluated_get(graph).data.vertices)
 heights.append(z)
for f,z in enumerate(heights,1):
 pb[root].location=arm.bones[root].matrix_local.to_3x3().inverted()@V((0,0,-z))
 pb[root].keyframe_insert('location',frame=f)
print('bones',len(bones),flush=True)
sc.frame_set(1)
def aim(o,p):o.rotation_euler=(V(p)*S-o.location).to_track_quat('-Z','Y').to_euler()
sc.world=b.data.worlds.new('Overcast');sc.world.color=(.23,.29,.49);sc.render.film_transparent=True;sc.use_nodes=True
nt=sc.node_tree;over=nt.nodes.new('CompositorNodeAlphaOver');over.inputs[1].default_value=(2.26,2.31,2.39,1);nt.links.new(nt.nodes.get('Render Layers').outputs[0],over.inputs[2]);nt.links.new(over.outputs[0],nt.nodes['Composite'].inputs[0])
b.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.20));floor=b.context.object;floor.name='Studio floor';floor.hide_render=False;floor.location.z=-.002
paper=paint('Sweep','F3F7FF',.3,.15);floor.data.materials.append(paper);floor.is_shadow_catcher=True
for loc,power,size,color in [((3,2,10),1460,5,(1,.86,.78)),((-6,-4,7),390,5,(.69,.8,1)),((8,-4,6),321,5,(1,.87,.76)),((-3,-4,10),1090,4,(.77,.88,1))]:
 b.ops.object.light_add(type='AREA',location=V(loc)*S);o=b.context.object;o.data.energy=power*S*S;o.data.shape='DISK';o.data.size=size*S;o.data.color=color;aim(o,(0,0,3))
b.ops.object.camera_add();cam=b.context.object;sc.camera=cam;cam.data.type='ORTHO'
sc.render.engine='CYCLES';sc.cycles.samples=3;sc.cycles.max_bounces=3;sc.cycles.use_denoising=True
sc.view_settings.view_transform='Standard';sc.view_settings.exposure=-1.32
def view(pos,w,target):
 cam.location=V(target)*S+V(pos)*S;aim(cam,target);cam.data.ortho_scale=w*S
 if pos==(0,0,25):cam.rotation_euler=(0,0,-pi/2)
def render(n,f,pos,w,t,dim=(1060,795)):
 floor.hide_render=False
 if '--final' in sys.argv and n!='Icon':
  dim=(1080,810) if n in ('Reference','Hover') else (720,540)
  sc.cycles.samples=5 if n=='Reference' else 3
 sc.cycles.samples=1 if '--preview' in sys.argv else 5 if n=='Reference' else 2
 sc.render.resolution_x,sc.render.resolution_y=dim
 sc.frame_set(f)
 if n in ('Side','Top','Rear','Front','QuarterRear'):
  sc.frame_set(34)
  for side in ('.L','.R'):
   pb['Wing'+side].rotation_quaternion=Quaternion((1,0,0,0))
  b.context.view_layer.update()
 view(pos,w,t);sc.render.filepath=str(out/(n+'.png'));b.ops.render.render(write_still=True)

hero=(19,-22,2.45);center=(-.38,0,2.52)
b.ops.object.select_all(action='DESELECT')
for ob in meshes:
 ob.select_set(True)
b.context.view_layer.objects.active=meshes[0]
b.ops.object.mode_set(mode='EDIT');b.ops.mesh.select_all(action='SELECT')
b.ops.uv.smart_project(angle_limit=1.16,island_margin=.002)
b.ops.object.mode_set(mode='OBJECT')
b.ops.object.select_all(action='DESELECT')
rig.select_set(True);b.context.view_layer.objects.active=rig
b.context.preferences.filepaths.save_version=0
sc.render.resolution_x=1280;sc.render.resolution_y=960
sc.frame_set(1);view(hero,8.31,center)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  space=area.spaces.active;space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False;space.shading.type='MATERIAL'
marker=paint('Scale marker','405275',.3)
human=b.data.collections.new('Scale guide - 1.80 m');sc.collection.children.link(human)
def person(seq):
 o=profile('Height reference',marker,root,[(-5+x/S,y/S,(z)/S,r/S,d/S) for x,y,z,r,d in seq],True,be=.015)
 meshes.remove(o);sc.collection.objects.unlink(o);human.objects.link(o)
person([(0,0,z,r,d) for z,r,d in [(.81,.105,.147),(1,.125,.162),(1.16,.114,.136),(1.37,.145,.188),(1.47,.087,.218),(1.52,.064,.066),(1.57,.053,.058),(1.61,.095,.077),(1.71,.107,.088),(1.772,.072,.064),(1.8,.022,.023)]])
for k in [-1,1]:
 person([(.047,.14*k,0,.132,.061),(.04,.14*k,.072,.121,.061),(0,.14*k,.11,.048,.046),(0,.127*k,.34,.068,.06),(.025,.124*k,.519,.058,.057),(0,.095*k,.82,.096,.081),(0,.08*k,.939,.105,.08)])
 person([(.08,.298*k,.73,.035,.022),(.079,.296*k,.826,.044,.026),(.056,.29*k,.92,.031,.028),(0,.28*k,1.13,.054,.047),(-.015,.255*k,1.22,.047,.049),(0,.212*k,1.404,.071,.067),(0,.182*k,1.472,.046,.039)])
human.hide_render=True;human.hide_viewport=True

b.ops.wm.save_as_mainfile(filepath=str(out/'Frostbite.blend'))

if '--preview' in sys.argv:
 for n,v in [('Side',(0,-25,1)),('Reference',hero),('Front',(25,0,1)),('Top',(0,0,25)),('Rear',(-25,0,1)),('QuarterRear',(-22,-22,4))]:
  render(n,34,v,9.64 if n=='Top' else 8.7,center,(396,297))
 sys.exit()
if True:
 for n,pos in [('Portrait',(25,0,.75)),('Profile',(17,-24,1.3))]:
  render(n,34,pos,4.56,(1.62,0,2.88),(720,558))
 if '--test' in sys.argv:sys.exit()
render('Reference',34,hero,8.31,center)
if '--quick' in sys.argv:sys.exit()
for name,f,v,w,t in [('Pounce',25,hero,10.24,(-.1,0,3.06)),('Stride',81,hero,8,center),('Neutral',1,hero,8.31,center),('Top',1,(0,0,25),9.62,(0,0,1.9)),('QuarterRear',34,(-22,-22,4),8.86,(-.37,0,2.52)),('Front',1,(25,0,1),8.59,(0,0,2.5)),('Side',1,(0,-25,1),7.8,center),('Rear',1,(-25,0,1),8.59,(0,0,2.5)),('Face',1,(19,-22,2),4.68,(1.62,0,2.86)),('Open',34,(21,-16,1),4.68,(1.62,0,2.86)),('Combat',12,(19,-19,2),8.46,center),('Icon',34,hero,8.31,center),('Scale',1,(0,-24,1),10.15,(-1.2,0,3.11))]:
 if name=='Scale':human.hide_viewport=False;human.hide_render=False
 render(name,f,v,w,t,(144,108) if name=='Icon' else (512,384))
