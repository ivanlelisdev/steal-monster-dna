from PIL import Image,ImageOps,ImageDraw,ImageFont
import sys
def sheet(names,w,h,cols,out):
 im=Image.new('RGB',(cols*w,((len(names)+cols-1)//cols)*(h+38)),'#F8FAFF')
 draw=ImageDraw.Draw(im)
 for i,n in enumerate(names):
  a=Image.open(n+'.png').convert('RGBA')
  if n=='Concept':a=a.crop((0,0,555,566))
  if n=='Reference' and cols==2:a=a.crop((0,0,1060,795))
  a=ImageOps.contain(a,(w,h))
  x=i%cols*w;y=i//cols*(h+38)
  im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
  draw.text((x+12,y+h+4),{'Concept':'Frostbite   /   Concept','Reference':'Frostbite   /   Blender · 34','Portable':'GLB   /   Reimport'}.get(n,n),fill='#112347',font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',17))
 im.save(out+'.png')
sheet(['Concept','Reference'],568,542,2,'Comparison')
if len(sys.argv)>1:
 sheet('Neutral Front Side Rear Face Open Combat Pounce Stride Scale Portable Icon'.split(),420,315,3,'Views')
 sheet('Neutral Front Side Rear Face Open Combat Pounce Stride Scale Portable Icon'.split(),260,195,3,'checkviews')


