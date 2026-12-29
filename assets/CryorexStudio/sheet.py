from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
def sheet(names,w,file):
 h=int(w*.75)
 im=Image.new('RGB',(w*3,((len(names)+2)//3)*(h+32)),'#f6f8ff')
 draw=ImageDraw.Draw(im)
 for i,n in enumerate(names):
  if not Path(n+'.png').exists():continue
  a=Image.open(n+'.png').convert('RGBA');a.thumbnail((w,h))
  x=i%3*w;y=i//3*(h+32)
  im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
  draw.text((x+w//2,y+h+13),dict(QuarterRear='REAR 3/4',Reference='FRONT 3/4',Portable='GLB REIMPORT',Face='CLOSED',Open='ROAR').get(n,n.upper()),font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',16),fill='#242044',anchor='mm')
 im.save(file+'.png')
sheet('Reference Front Side QuarterRear Rear Top Neutral Face Open Combat Stride Scale'.split(),320,'QA')
sheet('Reference Front Side QuarterRear Rear Top'.split(),650,'Views')
sheet('Neutral Face Open Combat Stride Scale'.split(),580,'Motion')
sheet('Concept Reference Portable'.split(),540,'Comparison')
