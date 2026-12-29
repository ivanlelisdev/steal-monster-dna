from PIL import Image,ImageDraw,ImageFont,ImageFilter
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];Q=D/'qa';R=D/'renders'
def font(n):return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
def put(sheet,im,x,y,w,h):
 im=im.copy();im.thumbnail((w,h),Image.Resampling.LANCZOS)
 sheet.paste(im,(x-im.width//2,y-im.height//2),im if im.mode=='RGBA' else None)
def png(n):
 a=Image.open(R/('NeonBat_'+n+'.png')).convert('RGBA')
 box=a.getchannel('A').getbbox()
 assert box[0]>0 and box[1]>0 and box[2]<a.width and box[3]<a.height,(n,box)
 print(n,box,(box[2]-box[0])/(box[3]-box[1]))
 return a.crop(box)
a=Image.new('RGB',(3072,2048),'white');d=ImageDraw.Draw(a);ink='#070e48'
d.text((1536,110),'NEON BAT',font=font(191),fill=ink,anchor='mm')
shadow=Image.open(Q/'Shadow.png').getchannel('A').filter(ImageFilter.GaussianBlur(28))
shadow=shadow.resize((660,95));sh=Image.new('RGBA',shadow.size,(53,82,166,0));yy,xx=np.mgrid[-1:1:95j,-1:1:660j]
mask=np.clip(1-xx**2-yy**2,0,1)**2
sh.putalpha(Image.fromarray((np.asarray(shadow)*mask*2.3).clip(0,255).astype('uint8')))
for i,(n,t) in enumerate(zip(['Hero','Front','Side','RearQuarter','Back','Top'],['FRONT ¾','FRONT','SIDE','REAR ¾','BACK','TOP'])):
 x=512+i%3*1024;y=572+857*(i//3)
 put(a,sh,x,y+330,670,95);put(a,png(n),x,y,965,540)
 d.text((x,y+416),t,font=font(75),fill=ink,anchor='mm')
a.save(R/'NeonBat_Turnaround.png');a.thumbnail((1152,800));a.save(Q/'Preview.png')
a=Image.new('RGB',(3000,1560),'white');d=ImageDraw.Draw(a)
for i,n in enumerate(['Front','Hero']):
 ref=Image.open(Q/(n+'Guide.png')).convert('RGB');pix=np.array(ref);y,x=np.where(pix[:,:,1]<149);ref=ref.crop((min(x),min(y),max(x)+1,max(y)+1))
 frames=[]
 for m in [ref,png(n)]:
  page=Image.new('RGB',(1000,620),'white');w=930;h=round(w*m.height/m.width);m=m.resize((w,h),Image.Resampling.LANCZOS);put(page,m,500,310,w,h);frames.append(page)
 for j,img in enumerate(frames+[Image.blend(*frames,.5)]):
  a.paste(img,(1000*j,780*i+100))
  d.text((500+j*1000,i*780+64),n.upper()+'   /   '+['REFERENCE','CYCLES','50% OVERLAY'][j],font=font(39),fill=ink,anchor='mm')
a.save(R/'NeonBat_ReferenceComparison.png');a.thumbnail((990,580));a.save(Q/'Compare.png')
a=Image.new('RGB',(220,104),'white');put(a,Image.open(Q/'icon.png').crop((0,19,215,168)),53,50,96,96);put(a,png('Hero'),163,50,96,96);a.save(Q/'IconCheck.png')

