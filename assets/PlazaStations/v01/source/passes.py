from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os
P=Path(__file__).resolve().parent.parent
names=['Trails','Leaderboard','Hybrids','Fusion','Sell']
im=Image.new('RGB',(5*332,7*357),'#9aafc8')
draw=ImageDraw.Draw(im)
for i,n in enumerate(names):
 for j,k in enumerate(['mask','clay','proof','turn','edge','rear','top']):
  a=Image.open(P/'renders'/(n+k+'.png')).convert('RGBA')
  x=i*332+(332-a.width)//2;y=j*357+25
  im.paste(a,(x,y),a)
  draw.text((x+6,y-23),n+' / '+k,fill='#092450',font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',15))
im.save(P/'review'/'passes.jpg',quality=94)
im.thumbnail((760,1200));im.save(Path(os.environ['TEMP'])/'passes.png')
