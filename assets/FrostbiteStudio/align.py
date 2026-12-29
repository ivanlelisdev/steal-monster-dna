from pathlib import Path
p=Path('frost.py');t=p.read_text()
i=t.index('   sh=meshes');j=t.index("   path('Forearm'",i)
t=t[:i]+"""   sh=meshes[-1]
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
""" +t[j:]
i=t.index("   claw=profile");j=t.index("paints=",i)
t=t[:i]+"""   claw=profile('Crystal toe',sky,foot,[(tx+.062,ty,.212,.137*w,.209),(tx+.135,ty,.183,.161*w,.193),(tx+.213,ty,.156,.148*w,.162),(tx+.261,ty,.133,.111*w,.136),(tx+.288,ty,.106,.064*w,.108)],shape=ring(10,.958),be=.009)
   band(claw,gem,[2,3],10)
   path('Paw flare',light,foot,[(tx+.122,ty+.017,.369,.006),(tx+.207,ty-.022,.3,.02),(tx+.257,ty-.039,.234,.019),(tx+.284,ty-.042,.148,.009),(tx+.289,ty-.037,.088,.002)],.003,5)
""" +t[j:]
t=t.replace("(.853,s*.562,.707,.446),(.897,s*.562,.648,.456)","(.839,s*.562,.756,.462),(.886,s*.562,.669,.472)")
t=t.replace('(.722,s*.562,1.015,.394),(.791,s*.562,.83,.414),(.942,s*.562,.556,.398)','(.705,s*.562,1.107,.368),(.791,s*.562,.83,.436),(.929,s*.562,.594,.457)')
t=t.replace("v.co.z-=.104*S","v.co.z-=.039*S").replace("v.co.x+=.084*S","v.co.x+=.053*S")
t=t.replace("v.co.z*=1.24;","v.co.z*=1.15;")
t=t.replace("v.co.y+=(y-side*.562)*.132*S","v.co.y+=(y-side*.562)*.135*S")
t=t.replace('(.929,','(.929,')
t=t.replace("14,-40,26","12,-32,20")
t=t.replace("(-18,-16,34)","(-14,-15,29)")
t=t.replace("(1.63,.693*s,2.813)","(1.63,.693*s,2.892)")
t=t.replace("(.399,s*.936,2.355)","(.22,s*.954,2.277)")
t=t.replace("(-.013-j*.116,(.69+j*.08)*s,4.15-j*.448)","(-.062-j*.128,(.69+j*.08)*s,4.106-j*.392)")
t=t.replace("(.92,s*1.013,3.521)","(.885,s*1.013,3.494)")
t=t.replace("pt(-.428,.71,3.041)","pt(-.36,.71,3.083)")
t=t.replace("pt(-.185,1.073,3.86)","pt(-.161,1.073,3.86)")
t=t.replace("pt(-.102,.005,.015)","pt(-.12,.005,.015)")
t=t.replace("pt(-.358,1.995,5.119)","pt(-.34,1.939,5.128)")
t=t.replace("pt(-.31,1.72,5.16)","pt(-.31,1.72,5.16)")
t=t.replace("pt(.88,1.079,4.849)","pt(.913,1.031,4.807)")
t=t.replace("(.18,.236,.44)","(.2,.25,.46)")
t=t.replace("sc.render.threads_mode='FIXED';sc.render.threads=6;","")
t=t.replace("samples=6 if n=='Reference' else 3","samples=5 if n=='Reference' else 2")
t=t.replace("('Crystal toe',sky","('Crystal toe',sky")
t=t.replace('profile(\'Paw\',fur if rear else snow','profile(\'Paw\',fur if rear else snow')
t=t.replace("rot(head,nod*.63+3 if f==25 else nod*.63,f)","rot(head,nod*.63+3 if f==25 else (-2 if f==34 else nod*.63),f)")
t=t.replace("(.05","(.05")
t=t.replace("(.052","(.052")
t=t.replace("  for j in range(0):","  for j in range(0):")
p.write_text(t)

