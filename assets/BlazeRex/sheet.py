from PIL import Image,ImageDraw,ImageFont
import os
from pathlib import Path
def font(n):return ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',n)
def pic(n):return Image.open('BlazeRex_'+n+'.png').convert('RGB')
def place(img,source,x,y,w,h):
 source.thumbnail((w,h),Image.Resampling.LANCZOS)
 img.paste(source,(x+(w-source.width)//2,y+(h-source.height)//2))
def layout(title,w,h):
 img=Image.new('RGB',(w,h),'white');d=ImageDraw.Draw(img);d.rectangle((0,0,w,146),'#311528')
 d.text((52,69),'BLAZE REX',font=font(75),fill='white',anchor='lm')
 d.text((w-54,72),title,font=font(36),fill='#ffb452',anchor='rm')
 return img,d
a,d=layout('24    /    VOLCANO     •     MODEL TURNAROUND',3300,1980)
for i,(n,label) in enumerate(zip(['FrontThreeQuarter','Front','Side','RearThreeQuarter','Back','Top'],['FRONT  ¾','FRONT','SIDE','REAR  ¾','BACK','TOP'])):
 x=i%3*1100;y=i//3*901+157
 place(a,pic(n),x,y,1100,817);d.text((x+550,y+834),label,font=font(36),fill='#502035',anchor='mm')
a.save('BlazeRex_Turnaround.png')
a.thumbnail((1080,720));a.save('review.png')
a,d=layout('DESIGN REVIEW     /     SOURCE AND RENDER',2700,2220)
for i,(label,u,n) in enumerate([('ORIGINAL ART','0b701eb2-e32a-401c-b769-c051f583a804','Hero'),('TURNAROUND','428c58f1-c6ce-4798-b547-9f2de851937e','Turnaround')]):
 y=177+i*1010
 for j,text in enumerate([label,'BLENDER   /   '+n.upper()]):
  d.text((j*1350+675,y+30),text,font=font(37),fill='#73354b',anchor='mm')
 src=Image.open(Path(os.environ['TEMP'])/('codex-clipboard-'+u+'.png'))
 place(a,src,0,y+75,1340,920);place(a,pic(n),1350,y+75,1340,920)
a.save('BlazeRex_ReferenceComparison.png')
