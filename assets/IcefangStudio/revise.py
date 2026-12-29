from pathlib import Path
p=Path('ice.py')
a=p.read_text(encoding='utf-8-sig').replace('32,12,-17','17,9,44').replace('4,23,-2','-10,20,47').replace('4,-69,87','12,-78,90').replace('-51,8,63','-52,6,55').replace('.83 if rear else 1.','.91 if rear else 1.18').replace('1.786,s*.672,3.161','1.854,s*.724,3.19').replace('1.101,s*1.04,3.554','1.136,s*1.079,3.537').replace('.213,.119,(.4,s,.12)', '.195,.14,(.4,s,.12)').replace('1.627,s*.365,2.54','1.851,s*.371,2.564').replace('1.29,s*.589,1.544','1.414,s*.692,1.403').replace('1.72,s*.185,2.485','1.87,s*.185,2.485').replace('1.679,s*.209,1.726','1.729,s*.209,1.569').replace('2.521,s*.241,3.025','2.533,s*.246,3.108').replace('1.666,s*.252,3.54','1.698,s*.24,3.627').replace('.123,.09)', '.141,.115)').replace('1.736,s*.586,3.332','1.736,s*.706,3.404').replace('(.682-.32*j','(.765-.32*j').replace('(.55,0,1.866,.737)','(.55,0,1.866,.681)').replace('1.377,0,2.49,.821','1.377,0,2.49,.736').replace('(.21,1.86,.66,.834)','(.14,1.86,.66,.834)').replace('(.41,1.87,.708,.867)','(.38,1.87,.708,.867)').replace('hero=(14,-24,1.8);center=(-.56,0,1.92)','hero=(15,-24,.75);center=(-.482,0,1.997)').replace('hero,7.87','hero,7.32').replace('exposure=-1.08','exposure=-1.33').replace('if f==25:', 'if f==25:').replace('arm=b.data.armatures',"""for o in meshes:
 key=o.vertex_groups[0].name
 if key.startswith('FootFront'):
  pivot=bones[key][0].copy();pivot.z=0
  for v in o.data.vertices:v.co=pivot+1.14*(v.co-pivot)
arm=b.data.armatures""")
p.write_text(a)
