from PIL import Image,ImageOps,ImageFont,ImageDraw
from pathlib import Path
def board(w):
 h=int(w*.79)
 im=Image.new('RGB',(3*w,2*h+80),'white')
 draw=ImageDraw.Draw(im)
 def label(x,y,t,n):draw.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',n),fill='#102550',anchor='mm')
 label(1.5*w,37,'FROSTBITE    /    BLENDER     •     ICEFANG × PYRO DRAKE',int(w*.055))
 for i,n in enumerate(['Reference','Front','Side','QuarterRear','Rear','Top']):
  a=Image.open(n+'.png').convert('RGB')
  x=i%3*w;y=80+(i//3)*h
  im.paste(ImageOps.contain(a,(w,int(.75*w))),(x,y))
  label(x+w/2,y+h-10,['FRONT ¾','FRONT','SIDE','REAR ¾','BACK','TOP'][i],int(w*.035))
 im.save('Turnaround.png' if w>400 else 'small.png')
board(360);board(512)
