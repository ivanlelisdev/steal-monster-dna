exec(open('half.py').read().split("r=sc.objects")[0])
for n,v in [('Paw',(16,24,6)),('Front',(25,0,1)),('Side',(0,23,1)),('Sole',(12,7,-18))]:
 render(n,1,v,2.99,(2.083,1.573,.739),(448,336))
