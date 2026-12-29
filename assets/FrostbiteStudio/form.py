from pathlib import Path
p=Path('frost.py');t=p.read_text()
i=t.index('   sh=meshes');j=t.index("   path('Forearm'",i)
t=t[:i]+"""   sh=meshes[-1]
   rows=[]
   for q in [1.19,1.56]:
    row=[]
    for k in range(12):
     a=sh.data.vertices[12+k].co/S;b0=sh.data.vertices[24+k].co/S
     v=a.lerp(b0,q-1)
     r=abs(v.x-.85)/.44
     v.z-=.389*r**2
     v.x=.84+(v.x-.84)*(1.106+.067*r)
     v.y=y+(v.y-y)*(1.168+.11*r)
     row.append(v)
    rows.append(row)
   loft('Shoulder arc',rows,gem,[up]*2,.009)
""" +t[j:]
i=t.index("   claw=profile");j=t.index("paints=",i)
t=t[:i]+"""   claw=profile('Crystal toe',sky,foot,[(tx+.054,ty,.188,.16*w,.191),(tx+.142,ty,.17,.179*w,.182),(tx+.204,ty,.159,.169*w,.161),(tx+.255,ty,.152,.157*w,.151),(tx+.287,ty,.145,.125*w,.141)],shape=ring(12,.74),be=.012)
   band(claw,gem,[3],12)
   path('Paw flare',light,foot,[(tx+.191,ty+.02,.322,.006),(tx+.249,ty-.027,.284,.026),(tx+.286,ty-.062,.227,.024),(tx+.292,ty-.079,.151,.013),(tx+.289,ty-.063,.072,.003)],.003,6)
""" +t[j:]
t=t.replace("if key.startswith('Foot'):\n     v.co.z*=1.23;v.co.x-=(x-1)*.171*S","""if key.startswith('Foot'):
     v.co.z*=1.24;v.co.x-=(x-1)*.172*S
     v.co.y+=(y-side*.562)*.132*S
    if key.startswith('Upper'):
     v.co.z+=.115*S*max(0,min(1,(z-1.38)*2.1))
    if key.startswith('Lower') and o.name.startswith(('Guard crest','Inlay','Vambrace','Luminous')):
     v.co.z-=.104*S
     v.co.x+=.084*S""")
t=t.replace("v.co.x-=.17*S","v.co.x-=.189*S\n    if key.startswith('Foot'):v.co.y+=(y-side*.562)*.187*S;v.co.z*=1.365")
t=t.replace("v.co.z-=S*[0,.12,.196,.23,.195,.132,.05,0,0,0,0,0][k]","v.co.z-=S*[0,.19,.32,.436,.369,.328,.265,.196,.157,.138,.129,.127][k]")
t=t.replace("v.x-=S*.54","v.x-=S*.54;v.z-=.176*S")
t=t.replace('(.903,.952','(.903,.952')
t=t.replace("(.957,.986*s,.687),(.731,1.111*s,1.282),.255,.215","(1.021,.945*s,.653),(.802,1.021*s,1.305),.259,.204")
t=t.replace("(.929,1.107*s,.702),(.776,1.204*s,1.133),.091,.104","(.97,1.108*s,.698),(.849,1.155*s,1.162),.079,.059")
t=t.replace("if f==34:angles=(33,-14,-19) if rear else (11,-30,19)","if f==34:angles=(33,-14,-19) if rear else (14,-40,26)")
t=t.replace("pt(.29,1.48,4.89)","pt(.29,1.48,4.89)")
t=t.replace("('Reference',34,hero,7.97,center)","('Reference',34,hero,7.97,center)")
t=t.replace("s*.562","s*.562")
t=t.replace("(.566","(.566")
t=t.replace("(.25,.32,.59)","(.18,.236,.44)").replace('1.32\ndef view','1.06\ndef view')
t=t.replace('(-6,-4,7),570','(-6,-4,7),390').replace('(-3,-4,10),1560','(-3,-4,10),1090')
t=t.replace("pt(-.262,.71,3.068)","pt(-.428,.71,3.041)")
t=t.replace("pt(-.079,1.073,3.86)","pt(-.185,1.073,3.86)")
t=t.replace("pt(-.108,.005,.015)","pt(-.102,.005,.015)")
t=t.replace('(.884','(.884')
t=t.replace('(.12','(.12')
t=t.replace("    if key.startswith('Foot'):", "    if key.startswith('Foot'):")
t=t.replace("sc.cycles.samples=8 if n=='Reference' else 3","sc.cycles.samples=6 if n=='Reference' else 3")
t=t.replace("if '--quick' in sys.argv:sys.exit()","if '--quick' in sys.argv:sys.exit()")
t=t.replace("sc.cycles.max_bounces=4","sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=6")
p.write_text(t)

