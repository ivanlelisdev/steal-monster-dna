from PIL import Image,ImageDraw,ImageFont,ImageOps
import numpy as np
ref=Image.open('Frostbite-Turnaround.png')
out=Image.new('RGB',(1500,1420),'#EDF2FB')
draw=ImageDraw.Draw(out)
font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',21)
for i,(label,name,rect) in enumerate([('FRONT ¾','Reference',(42,89,493,496)),('FRONT','Front',(521,111,988,498)),('SIDE','Side',(998,95,1511,498)),('REAR ¾','QuarterRear',(48,547,498,946)),('BACK','Rear',(515,541,992,945)),('TOP','Top',(992,540,1517,958))]):
 x=i%2*750;y=i//2*474
 draw.text((x+19,y+12),label+'    /    ART                                      BLENDER',fill='#16254F',font=font)
 for k,im in enumerate([ref.crop(rect),Image.open(name+'.png')]):
  a=np.array(im.convert('RGB'))
  yy,xx=np.where(a[:,:,0]<168)
  im=im.crop((min(xx),min(yy),max(xx)+1,max(yy)+1)).convert('RGB')
  im=ImageOps.contain(im,(361,390))
  out.paste(im,(x+k*374+(374-im.width)//2,y+48+(405-im.height)//2))
out.save("Six-Angle-Comparison.png")
out.resize((900,852)).save('overview.png')

