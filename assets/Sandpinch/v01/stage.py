"""Bake in an isolated copy so existing upload logs and registered textures stay intact."""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[3]
assets = root/'assets/StaticExports'
out = assets/'Sandpinch'
def read(path):
    return json.loads(path.read_text())

with tempfile.TemporaryDirectory() as folder:
    work = Path(folder)
    target = work/'assets/StaticExports'
    target.mkdir(parents=True)
    (work/'shared').mkdir()
    for src in (root/'shared').glob('*.luau'):
        shutil.copy(src,work/'shared')
    for src in (root/'assets').glob('bake_mutations.*'):
        shutil.copy(src,target.parent)
    for src in assets.glob('*.png'):
        shutil.copy(src,target)
    shutil.copy(out/'Sandpinch.png',target)
    manifest = {k:v for k,v in read(assets/'manifest.json').items() if not k.startswith('Pet8_')}
    manifest.update(read(out/'parts.json'))
    (target/'manifest.json').write_text(json.dumps(manifest))
    atlas = Image.open(target/'Portrait0.png').convert('RGBA')
    atlas.paste(Image.open(out/'Pet8.png'),(384,192))
    atlas.save(target/'Portrait0.png')
    subprocess.run([sys.executable,str(target.parent/'bake_mutations.py')],check=True,cwd=work)
    known = read(assets/'variant_ids.json')
    missing = {k:h for k,h in read(target/'variants.json')['hashes'].items() if h not in known}
    assert all(k.endswith(('_Portrait0','_Sandpinch')) for k in missing)
    (out/'Variants').mkdir(exist_ok=True)
    for key in missing:
        shutil.copy(target/'Variants'/(key+'.png'),out/'Variants')
    shutil.copy(target/'Portrait0.png',out)
    shutil.copy(target/'variants.json',out)
    print(len(missing),'unregistered textures')
