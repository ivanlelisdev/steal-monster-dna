from pathlib import Path
p=Path('frost.py');t=p.read_text()
i=t.index("   path('Shoulder arc'");j=t.index("   path('Forearm'",i)
t=t[:i]+"""   sh=meshes[-1]
   rows=[]
   for idx in [1.35,1.63]:
    row=[]
    for k in range(12):
     a=sh.data.vertices[12+k].co/S;b0=sh.data.vertices[24+k].co/S
     v=a.lerp(b0,idx-1)
     v.z-=.115*abs(v.x-.84)/.45
     v.x=.84+(v.x-.84)*1.112
     v.y=y+(v.y-y)*1.12
     row.append(v)
    rows.append(row)
   loft('Shoulder arc',rows,gem,[up]*2,.009)
""" +t[j:]
t=t.replace("for j in range(0):","""for v in meshes[-1].data.vertices:
 x,y,z=v.co/S
 if x>1.8 and z<2.54:
  v.co.z=S*max(z,2.54-max(0,2.2-x)*.65)
for j in range(0):""")
t=t.replace("(2.01,0,2.518,.335,.082),(2.32,0,2.524,.36,.086),(2.701,0,2.552,.318,.051)","(1.935,0,2.399,.269,.121),(2.32,0,2.489,.314,.094),(2.701,0,2.541,.275,.05)")
t=t.replace('2.739,s*.093,2.481,.014','2.739,s*.093,2.422,.014')
t=t.replace("(.684,y,.963,.335)","(.684,y,.963,.371)")
t=t.replace("(.903,.952*s,.687),(.733,1.104*s,1.306),.226,.192","(.957,.986*s,.687),(.731,1.111*s,1.282),.255,.215")
t=t.replace("(.9,1.032*s,.702),(.776,1.194*s,1.146),.099,.066","(.929,1.107*s,.702),(.776,1.204*s,1.133),.091,.104")
t=t.replace("(.853,s*.562,.722,.453),(.897,s*.562,.642,.463)","(.853,s*.562,.707,.446),(.897,s*.562,.648,.456)")
t=t.replace('v.co.z*=1.14;v.co.x-=(x-1)*.134*S','v.co.z*=1.23;v.co.x-=(x-1)*.171*S')
t=t.replace('tx-.164,ty,.409','tx-.164,ty,.473').replace('tx-.024,ty,.31','tx-.024,ty,.382')
t=t.replace("(.29","(.29")
t=t.replace("(-.358,1.995,5.119)","(-.358,1.995,5.119)")
t=t.replace("pt(.128,1.34,4.53)","pt(.119,1.34,4.53)")
t=t.replace("(.411","(.411")
t=t.replace("('Pounce',25,hero,9.4,center)","('Pounce',25,hero,10.24,(-.1,0,3.06))")
t=t.replace("for name,f,v,w,t in [","for name,f,v,w,t in [")
t=t.replace("sc.cycles.samples=6 if n==\"Reference\" else 2","sc.cycles.samples=8 if n=='Reference' else 3")
t=t.replace("('Saber','FFE3BC'","('Saber','FFE7CC'")
t=t.replace("if o.name.startswith(('Haunch'", "if o.name.startswith(('Haunch'")
t=t.replace('1.195\ndef view','1.32\ndef view')
t=t.replace("(.24,.3,.54)","(.25,.32,.59)")
t=t.replace("1.63*S","1.63*S")
p.write_text(t)
p=Path('export.py');p.write_text(p.read_text().replace("('Nose','Orbit','Brow','Vambrace','Wing hook','Whisker pad','Guard crest')","('Nose','Orbit','Brow')"))

