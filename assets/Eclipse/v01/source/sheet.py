from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
D=Path(__file__).resolve().parents[1];R=D/'renders';Q=D/'qa'
def white(file):
 a=Image.open(file).convert('RGBA');bg=Image.new('RGB',a.size,'white');bg.paste(a,(0,0),a);return bg
def label(a,x,y,t,n):
 ImageDraw.Draw(a).text((x,y),t,anchor='mm',font=ImageFont.truetype('arialbd.ttf',n),fill='#0b1041')
def paste(a,b,x,y,w,h):
 b.thumbnail((w,h),Image.Resampling.LANCZOS);a.paste(b,(x-b.width//2,y-b.height//2))
page=Image.new('RGB',(3072,2048),'white')
label(page,1536,80,'ECLIPSE',144);label(page,1536,186,'Icefang × Neon Bat',61)
for i,(n,t) in enumerate(zip(['Hero','Front','Side','RearQuarter','Back','Top'],['FRONT ¾','FRONT','SIDE','REAR ¾','BACK','TOP'])):
 x=512+i%3*1024;y=622+905*(i//3)
 paste(page,white(Q/('Final'+n+'.png')),x,y,1000,806)
 label(page,x,y+426,t,52)
page.save(R/'Eclipse_Turnaround.png');page.thumbnail((1080,720));page.save(Q/'Preview.png')
a=Image.new('RGB',(1320,1058),'white');a.paste(white(Q/'FinalCompare.png'),(0,68))
for i,n in enumerate(['REFERENCE','BLENDER','50% OVERLAY']):label(a,220+i*440,38,n,25)
a.save(R/'Eclipse_Comparison.png')
a=Image.new('RGB',(1320,1060),'white')
for j,n in enumerate(['Hero','Front','Side']):
 im=white(Q/('Detail'+n+'.png'));a.paste(im.crop((60,0,500,490)),(j*440,521))
 ref=white(Q/(n+'Guide.png'));xx,yy=[(110,216),(194,211),(110,212)][j]
 a.paste(ref.crop((xx-110,yy-122,xx+110,yy+123)).resize((440,490)),(j*440,0))
 label(a,j*440+220,1031,['FRONT ¾','FRONT','SIDE'][j],22)
a.save(R/'Eclipse_Face.png');a.thumbnail((810,670));a.save(Q/'FaceSheet.png')
im=white(D.parents[1]/'concepts/Collectors.png');w=im.width//6;h=im.height//5
a=Image.new('RGB',(288,96),'white')
for j,z in enumerate([im.crop((5*w,2*h,6*w,3*h)),white(R/'Eclipse_Hero.png'),im.crop((3*w,4*h,4*w,5*h))]):paste(a,z,48+96*j,48,96,96)
a.save(Q/'Icons.png')

