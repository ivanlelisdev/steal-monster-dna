exec(open('half.py').read().split("r=sc.objects")[0])
for n,v in [('Paw',(16,24,6)),('PawFront',(25,0,1)),('PawSide',(0,23,1)),('Sole',(12,7,-18))]:
 render(n,1,v,2.99,(2.083,1.573,.739),(448,336))
for n,f,pos in [('Front',1,(25,0,1)),('Side',1,(0,25,1)),('Rear',1,(-25,0,1)),('Neutral',1,(22,-16,3)),('Combat',12,(16,24,3)),('Stride',85,(16,24,3)),('Icon',1,(16,24,3))]:
 render(n,f,pos,8.72,(.153,0,2.49),(152,114) if n=='Icon' else (568,426))
