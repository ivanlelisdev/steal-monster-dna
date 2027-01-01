from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import os
os.chdir(Path(__file__).resolve().parent.parent/'v02')
font=ImageFont.truetype('arialbd.ttf',27)
allviews=Image.new('RGB',(2400,6*258),'#091323')
for a in [1,4,7,10]:
 key=f'{a:02}-{a+2:02}'
 out=Image.new('RGB',(2500,1545),'#091323')
 pair=Image.new('RGB',(3180,990),'#091323')
 original=Image.open(Path.home()/'Downloads/Base-Evolution-v01/References'/(key+'.png'))
 for j in range(3):
  n=a+j
  frame=Image.open('Research.png' if n==1 else f'L{n:02}.png')
  frame.load()
  assert frame.size==(2500,505)
  out.paste(frame,(0,j*515))
  h=original.height/3
  pair.paste(original.crop((0,j*h,original.width,(j+1)*h)).resize((1580,316)),(0,j*330))
  pair.paste(frame.resize((1580,316)),(1600,j*330))
  x=(n-1)%2*1200;y=(n-1)//2*258
  allviews.paste(frame.resize((1194,242)),(x,y))
  draw=ImageDraw.Draw(allviews);draw.rectangle((x,y,x+61,y+36),fill='#091323');draw.text((x+12,y+2),f'{n:02}',font=font)
 out.save(key+'.jpg',quality=96)
 pair.save('Compare'+key+'.jpg',quality=95)
allviews.save('Review.jpg',quality=96)
