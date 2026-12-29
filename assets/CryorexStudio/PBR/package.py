from zipfile import ZipFile,ZIP_DEFLATED
from pathlib import Path
from PIL import Image
import json,struct
for folder,count in [('Game',13724),('Delivery',22404)]:
 p=Path(folder)/'Cryorex.glb'
 raw=p.read_bytes()
 data=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
 assert len(data['skins'][0]['joints'])==24
 mat=data['materials'][0]
 assert 'normalTexture' in mat and 'emissiveTexture' in mat and 'metallicRoughnessTexture' in mat['pbrMetallicRoughness']
 assert data['accessors'][data['meshes'][0]['primitives'][0]['indices']]['count']==count*3
 for f in Path(folder).glob('*.png'):
  im=Image.open(f);assert im.size==(1024,1024)
  if 'Metallic' in f.name:assert not im.getbbox()
  else:assert im.getbbox()
print('Maps and GLBs OK')
with ZipFile('Cryorex-PBR.zip','w',ZIP_DEFLATED) as z:
 for p in [*Path('Delivery').glob('*'),*Path('Game').glob('*'),*map(Path,'Cryorex.blend Readme.txt checks.txt Reference.png Icon.png Views.png Motion.png Comparison.png QA.png Game.png Shoulders.png Surface.png Detail.png'.split())]:z.write(p)
with ZipFile('Cryorex-PBR.zip') as z:assert z.testzip()==None;print(len(z.namelist()))
