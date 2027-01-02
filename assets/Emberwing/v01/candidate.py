"""Bake against an isolated manifest so the playable registry stays intact."""
import json, shutil, subprocess, sys
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parents[2]
root=base/'StaticExports'
out=root/'Emberwing'
staging=out/'candidate'
staging.mkdir(exist_ok=True)
def read(file):
    return json.loads(file.read_text())
manifest={k:v for k,v in read(root/'manifest.json').items() if not k.startswith('Pet10_')}
manifest.update(read(out/'parts.json'))
assert len(manifest)==499
(staging/'manifest.json').write_text(json.dumps(manifest))
for name in {v[4] for k,v in manifest.items() if k.startswith('Pet')} | {'Portrait0','Portrait1'}:
    file=name+'.png'
    shutil.copyfile((out if name=='Emberwing' else root)/file,staging/file)
page=Image.open(root/'Portrait0.png')
page.paste(Image.open(out/'Pet10.png'),(768,192))
page.save(out/'Portrait0.png')
page.save(staging/'Portrait0.png')
subprocess.run([sys.executable,str(base/'bake_mutations.py'),str(staging)],check=True)
ids=read(root/'variant_ids.json')
missing={k:v for k,v in read(staging/'variants.json')['hashes'].items() if v not in ids}
assert all(k.split('_')[1] in ('Emberwing','Portrait0') for k in missing)
dest=out/'Variants'
dest.mkdir(exist_ok=True)
for k in missing:
    shutil.copyfile(staging/'Variants'/(k+'.png'),dest/(k+'.png'))
(staging/'missing.json').write_text(json.dumps(missing,indent=2))
print(len(missing),'changed mutation images')
