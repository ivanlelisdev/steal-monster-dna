navy=paint('Midnight','102957',.42)
for s,l in [(-1,'.R'),(1,'.L')]:
 def pt(x,y,z):return V((x,y*s,z))
 shoulder=pt(.44,.37,2.33);el=pt(-.41,.79,3.08);wrist=pt(-.12,1.63,4.89)
 armwing=bone('Wing'+l,shoulder,el,body)
 wristbone=bone('Carpal'+l,el,wrist,armwing)
 fan=bone('Fan'+l,wrist,pt(-1.91,3.13,3.1),wristbone)
 path('Alula'+l,navy,[armwing,armwing,blend(armwing,wristbone,.5),wristbone,wristbone,wristbone],[(*shoulder,.235),(*pt(-.06,.66,2.71),.186),(*el,.168),(*pt(-.36,1.14,3.86),.126),(*pt(-.21,1.46,4.53),.115),(*wrist,.135)])
 path('Wing hook'+l,deep,fan,[(*pt(-.49,1.81,5.12),.029),(*pt(-.21,1.69,5.05),.185),(*wrist,.225),(*pt(.18,1.57,4.998),.158),(*pt(.42,1.57,4.92),.091),(*pt(.55,1.59,4.82),.016)])
 tips=[pt(-.41,.79,3.08),pt(-1.54,1.56,2.56),pt(-2.14,2.87,2.29),pt(-1.96,3.97,3.39)]
 bends=[pt(-.32,-.23,.13),pt(-.19,.05,.43),pt(-.06,.31,.75),pt(.09,.5,.57)]
 def rib(i,t):return wrist.lerp(tips[i],t)+sin(t*pi)*bends[i]
 for i in range(1,4):
  path('Spar'+l,navy,fan,[(*rib(i,k/10),(.109 if i==3 else .074)*(1-(k/10)**2*.96)) for k in range(11)],.008,8)
 for i in range(3):
  def surf(t,u):
   p=rib(i,t).lerp(rib(i+1,t),u)
   p.z+=sin(pi*u)*(.32*t**3+.06*t)
   p.x-=.092*sin(pi*u)*sin(t*pi)
   return p
  def wt(t,u):
   if i:return fan
   a=1-u
   return {fan:u,wristbone:a*(1-t**7*.5),armwing:a*t**7*.5}
  rows=[];weights=[]
  for k in range(17):
   t=.041+.959*k/16
   rows.append([surf(t,j/10)+V((d*.018,0,0)) for d in (1,-1) for j in (range(11) if d==1 else range(10,-1,-1))])
   weights.append(fan)
  o=loft('Frostfire sail'+l,rows,paints[0],weights,0)
  for m in paints[1:]:o.data.materials.append(m)
  for f in o.data.polygons:
   f.material_index=min(15,max(0,(f.index-2)//22));f.use_smooth=True
  if not i:
   for v in o.data.vertices:
    u=min(v.index%22,21-v.index%22)/10
    for name,val in wt(.041+.959*(v.index//22)/16,u).items():
     g=o.vertex_groups.get(name) or o.vertex_groups.new(name=name);g.add([v.index],val,'REPLACE')
  for j,seq in enumerate([[(.29,.32),(.44,.48),(.55,.46),(.67,.57),(.73,.51),(.88,.64),(.98,.62)],[(.55,.46),(.63,.26),(.74,.18),(.8,.04)],[(.67,.57),(.74,.79),(.87,.86)]]):
   path('Frostfire vein'+l,light,[wt(t,u) for t,u in seq],[(*surf(t,u),.006 if k in (0,len(seq)-1) else .026 if not j else .021) for k,(t,u) in enumerate(seq)],0,6)
 for j in range(3):
  tuft('Crown sweep',snow,head,(1.94-j*.17,.49*s,3.18-j*.18),(.45-j*.15,(.69+j*.08)*s,4.04-j*.43),.262,.174,(0,s,.6))
 tuft('Blade',snow,head,(1.99,.667*s,2.71),(.99,s*.902,1.818),.284,.168,(0,s,0))
 tuft('Brow ice',snow,head,(2.39,.54*s,3.092),(1.09,.954*s,3.568),.218,.159,(.48,s,.35))
 tuft('Ridge',sky,head,(2.12,s*.27,3.334),(1.22,s*.37,3.986),.187,.133)
 low='LowerFront'+l
 path('Vambrace',deep,low,[(.722,s*.562,.996,.34),(.791,s*.562,.83,.381),(.942,s*.562,.556,.398)],.026,12)
 path('Luminous cuff',gem,low,[(.908,s*.562,.629,.392),(.94,s*.562,.555,.402)],.012,12)
 tuft('Guard crest',blue,low,(.942,.877*s,.56),(.491,1.018*s,1.312),.186,.142,(0,s,.2))
 tuft('Inlay',gem,low,(.926,.994*s,.561),(.726,1.044*s,.919),.071,.048,(0,s,.2))
 for j in range(3):
  tuft('Dorsal',blue,body,(.28-.36*j,.13*s,2.583-.13*j),(-.51-.32*j,.17*s,2.933-.22*j),.164,.13)

