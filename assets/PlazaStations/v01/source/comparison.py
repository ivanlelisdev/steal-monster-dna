from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import os,sys
P=Path(__file__).resolve().parent.parent
T=Path(os.environ['TEMP'])
names='Trails Leaderboard Hybrids Fusion Sell'.split()
refs=[Image.open(T/f'codex-clipboard-{guid}.png').convert('RGB') for guid in ['5723b138-ee7f-450a-b89e-5d8d1b85ab4b','90631784-9a69-4a5b-8e45-93474d7c7664']]
def sheet(mode):
 out=Image.new('RGB',(1680,5*540),'#e8f0fa')
 draw=ImageDraw.Draw(out);font=ImageFont.truetype('C:/Windows/Fonts/ARLRDBD.TTF',22)
 for i,(n,x,f,w,span,h) in enumerate(zip(names,[373,1251,396,864,1350],[753,744,729,728,723],[519,619,460,430,473],[6.95,5.75,7.1,7.52,6.9],[2.95,2.32,3.08,3.25,2.98])):
  render=Image.open(P/'renders'/(n+'Front.png')).convert('RGBA')
  scale=w/5.32;y=f-h*scale;u=span*scale/2
  ref=refs[int(i>=2)].crop((round(x-u),round(y-u),round(x+u),round(y+u))).resize((496,496))
  for j,(label,img) in enumerate([('REFERENCE',ref),('FRONT',render),('ANGLE',Image.open(P/'renders'/(n+'Angle.png')))]):
   im=img.convert('RGBA').resize((496,496),Image.Resampling.LANCZOS)
   pos=(j*560+32,i*540+37)
   if mode=='overlay' and j==1:
    out.paste(ref,pos);im.putalpha(im.getchannel('A').point(lambda a:a//2));label='50% OVERLAY'
   out.paste(im,pos,im);draw.text((pos[0],pos[1]-31),n.upper()+'    /    '+label,font=font,fill='#142644')
 out.save(P/'review'/(mode+'.jpg'),quality=95)
 out.resize((840,1350)).save(T/(mode+'.png'))
for mode in ['compare','overlay']:sheet(mode)
