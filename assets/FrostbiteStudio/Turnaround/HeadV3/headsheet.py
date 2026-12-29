from PIL import Image,ImageDraw,ImageOps,ImageFont
a=Image.open('Frostbite-Turnaround.png')
sheet=Image.new('RGB',(1060,930),'#eff3fb')
d=ImageDraw.Draw(sheet)
for i,(label,box,render) in enumerate([('FRONT',(656,133,882,381),'Portrait'),('THREE-QUARTER',(195,145,490,383),'Profile')]):
 for k,im in enumerate([a.crop(box),Image.open(render+'.png')]):
  if k:
   im=im.crop((67,0,653,558)) if not i else im.crop((0,0,720,558))
  im=ImageOps.contain(im,(520,404))
  x=k*530;y=i*465
  d.text((x+20,y+15),label+'     /     '+('BLENDER' if k else 'CONCEPT'),font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',19),fill='#102757')
  sheet.paste(im,(x+(530-im.width)//2,y+48+(404-im.height)//2))
sheet.save('Head-Comparison.png')
sheet.resize((795,698)).save('review.png')
