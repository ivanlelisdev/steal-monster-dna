"""Run with Lune on PATH after static_export.py, then register uploaded PNG hashes."""
import hashlib, json, subprocess, tempfile, sys
from pathlib import Path
from PIL import Image

assets = Path(__file__).resolve().parent
root = Path(sys.argv[1]) if len(sys.argv)>1 else assets / 'StaticExports'
parts = json.loads((root/'manifest.json').read_text())
maps = {}
for key, part in parts.items():
    if key.startswith('Pet'):
        species = key.split('_')[0][3:]
        assert maps.setdefault(species,part[4]) == part[4]
out = root/'Variants'
out.mkdir(exist_ok=True)
if (out/'results.log').exists() or (out/'uploads.log').exists():
    raise SystemExit('Archive previous upload logs before replacing the PNGs.')
hashes = {}
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)
    for name in set(maps.values()):
        im = Image.open(root/(name+'.png')).convert('RGBA')
        assert im.width == im.height
        (path/name).write_bytes(im.tobytes())
    for i in maps:
        page, cell = divmod(int(i)-1,25)
        im = Image.open(root/f'Portrait{page}.png').convert('RGBA')
        x,y = cell%5*192,cell//5*192
        (path/('P'+i)).write_bytes(im.crop((x,y,x+192,y+192)).tobytes())
    subprocess.run(['lune','run',str(assets/'bake_mutations.luau'),tmp],check=True)
    def save(name,im):
        target = out/(name+'.png')
        im.save(target,compress_level=2)
        hashes[name] = hashlib.sha256(target.read_bytes()).hexdigest()
    for p in sorted(path.glob('*_Swatches')):
        prefix = p.name.split('_')[0]+'_'
        for name in sorted(set(maps.values())):
            save(prefix+name,Image.frombytes('RGBA',(512,512),(path/(prefix+name)).read_bytes()))
        pages = {}
        for i in maps:
            page, cell = divmod(int(i)-1,25)
            if page not in pages:
                pages[page] = Image.new('RGBA',(960,960))
            tile = Image.frombytes('RGBA',(192,192),(path/(prefix+'P'+i)).read_bytes())
            pages[page].paste(tile,(cell%5*192,cell//5*192))
        for page,im in pages.items():
            save(prefix+'Portrait'+str(page),im)
assert hashes
(root/'variants.json').write_text(json.dumps(dict(maps=maps,hashes=hashes),indent=2))
print(len(hashes),len(set(hashes.values())))
