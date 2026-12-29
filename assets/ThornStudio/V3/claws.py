exec(open('check.py').read().replace(" if t('Muzzle')", """ claws=[BVHTree.FromObject(o,g) for o in r.children if o.name.startswith(('Ivory talon','Side talon'))]
 assert len(claws)==6 and not any(a.overlap(c) for j,a in enumerate(claws) for c in claws[:j]),i
 if t('Muzzle')"""))
