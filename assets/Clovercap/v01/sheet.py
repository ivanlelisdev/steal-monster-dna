from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
canvas=Image.new('RGB',(3072,2048),'white');d=ImageDraw.Draw(canvas)
def label(x,y,t,size):
 d.text((x,y),t,font=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',size),fill='#071444',anchor='mm')
label(1536,83,'CLOVERCAP',153)
for i,(n,title) in enumerate(zip(['Hero','Front','Side','Quarter','Rear','Top'],['FRONT ¾','FRONT','SIDE','REAR ¾','BACK','TOP'])):
 im=Image.open('Delivery/'+n+'.png').convert('RGBA')
 import numpy as np
 rgba=np.array(im);a=rgba[:,:,3].astype(float)/255
 y,x=np.mgrid[:im.height,:im.width]/im.width
 shadow=(rgba[:,:,:3].max(axis=2)<8)&(a<.999)
 weight=np.clip((.5-abs(x-.5))*9,0,1)*np.clip((1-y)*10,0,1)
 a[shadow]=(weight*np.maximum(0,(a-.12)/.88)**1.65*.67)[shadow]
 rgba[shadow,:3]=[63,90,148];rgba[:,:,3]=a*255
 im=Image.fromarray(rgba)
 w=Image.new('RGB',im.size,'white');w.paste(im,mask=im.getchannel('A'))
 x=512+(i%3)*1024;y=133+i//3*926
 canvas.paste(w.resize((842,842),Image.Resampling.LANCZOS),(x-421,y))
 label(x,y+858,title,66)
 if i in (0,1):
  ref=Image.open('qa/guide%d.png'%i).convert('RGB')
  Image.blend(ref,w.resize(ref.size),.5).save('qa/match%d.png'%i)
 if i==0:
  icons=Image.new('RGB',(192,96),'white');icons.paste(Image.open('qa/icon.png'));icons.paste(w.resize((96,96)),(96,0));icons.save('qa/IconCheck.png')
  w.resize((640,640)).save('qa/Review.png')
canvas.save('Delivery/Clovercap_Sheet.png')
canvas.resize((990,660)).save('qa/Sheet.png')
ref=Image.open('../../concepts/Clovercap-Turnaround.png').convert('RGB')
pair=Image.new('RGB',(3096,1120),'white');d=ImageDraw.Draw(pair)
label(768,49,'REFERENCE',45);label(2328,49,'BLENDER  /  V01',45)
pair.paste(ref,(0,96));pair.paste(canvas.resize(ref.size),(1560,96));pair.save('Delivery/Comparison.png')

