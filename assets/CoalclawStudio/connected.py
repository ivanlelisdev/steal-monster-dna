exec(open('check.py').read().split('feet=')[0])
ts={o.name:BVHTree.FromObject(o,g) for o in r.children}
seen={'Mantle'}
for _ in range(15):
 seen.update([k for k in ts if k not in seen and any(ts[k].overlap(ts[j]) for j in seen)])
print(set(ts)-seen)
