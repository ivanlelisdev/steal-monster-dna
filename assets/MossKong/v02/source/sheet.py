from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];R=D/'renders';Q=D/'qa'
def white(file):
 a=Image.open(file).convert('RGBA');bg=Image.new('RGB',a.size,'white');bg.paste(a,(0,0),a);return bg
def label(a,x,y,t,n):
 ImageDraw.Draw(a).text((x,y),t,anchor='mm',font=ImageFont.truetype('arialbd.ttf',n),fill='#090e41')
def paste(a,b,x,y,w,h):
 b.thumbnail((w,h),Image.Resampling.LANCZOS);a.paste(b,(x-b.width//2,y-b.height//2))
page=Image.new('RGB',(3072,2048),'white')
label(page,1536,89,'MOSS KONG',153)
for i,(n,t) in enumerate(zip(['Hero','Front','Side','RearQuarter','Back','Top'],['FRONT ¾','FRONT','SIDE','REAR ¾','BACK','TOP'])):
 x=512+i%3*1024;y=548+932*(i//3)
 raw=np.array(Image.open(Q/('Final'+n+'.png')).convert('RGBA'))
 # Composite the Cycles shadow catcher over the blue-white studio sweep.
 opacity=raw[:,:,3]/255.
 shadow=(raw[:,:,:3].max(axis=2)<8)&(opacity<1)
 yy,xx=np.indices(opacity.shape)
 edge=np.clip(np.minimum(xx,959-xx)/68,0,1)
 opacity[shadow]=(opacity**1.36*edge)[shadow]
 raw[shadow,:3]=(88,112,161)
 im=Image.fromarray(np.uint8(raw[:,:,:3]*opacity[:,:,None]+255*(1-opacity[:,:,None])))
 if n in ('Front','Back'):im=im.crop((0,83,960,877))
 paste(page,im,x,y,1000,827)
 label(page,x,y+434,t,60)
page.save(R/'MossKong_Turnaround.png');page.thumbnail((1170,780));page.save(Q/'Preview.png')
a=Image.new('RGB',(1320,1058),'white');a.paste(white(Q/'FinalCompare.png'),(0,68))
for i,n in enumerate(['REFERENCE','BLENDER','50% OVERLAY']):label(a,220+i*440,38,n,25)
a.save(R/'MossKong_Comparison.png')
im=white(D.parents[1]/'concepts/Collectors.png');w=im.width//6;h=im.height//5
a=Image.new('RGB',(192,96),'white')
for i,z in enumerate([im.crop((w,0,w*2,h)),white(R/'MossKong_Hero.png')]):paste(a,z,48+i*96,48,96,96)
a.save(Q/'Icons.png')
