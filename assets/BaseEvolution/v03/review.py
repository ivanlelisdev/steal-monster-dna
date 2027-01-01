"""Reference and render comparisons only. No retouching or color adjustment."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os
base=Path(__file__).resolve().parent
os.chdir(base)
old=base.parent/'v02'
font=ImageFont.truetype('arialbd.ttf',28)
sheet=Image.new('RGB',(2600,6*280),'#10172a')
for k in range(1,13,3):
 key=f'{k:02}-{k+2:02}'
 ref=Image.open(old/f'Compare{key}.jpg')
 page=Image.new('RGB',(2600,3*548),'#10172a')
 proof=Image.new('RGB',(3*1588,1032),'#10172a')
 for c,t in enumerate(['APPROVED CONCEPT','V02    /    BASELINE','V03    /    BLENDER']):
  ImageDraw.Draw(proof).text((c*1588+12,7),t,font=font)
 for j in range(3):
  n=j+k;im=Image.open(f'L{n:02}.png')
  assert im.size==(2600,536)
  v2=Image.open(old/('Research.png' if n==1 else f'L{n:02}.png'))
  for col,frame in enumerate([ref.crop((0,j*330,1580,j*330+316)),v2,im]):
   proof.paste(frame.resize((1580,320),Image.Resampling.LANCZOS),(col*1588,44+j*330))
  page.paste(im,(0,j*548))
  x=((n-1)%2)*1300;y=(n-1)//2*280
  sheet.paste(im.resize((1294,266),Image.Resampling.LANCZOS),(x,y))
  d=ImageDraw.Draw(sheet);d.rectangle((x,y,x+53,y+36),fill='#10172a');d.text((x+10,y+2),f'{n:02}',font=font)
 page.save(key+'.jpg',quality=96,subsampling=0)
 proof.save('Compare'+key+'.jpg',quality=95,subsampling=0)
sheet.save('Review.jpg',quality=95,subsampling=0)
