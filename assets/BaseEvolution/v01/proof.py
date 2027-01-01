"""Assemble proof sheets from Blender output and the local approved contact sheets."""
from pathlib import Path
import os,json,hashlib,subprocess,math
from PIL import Image,ImageDraw,ImageFont,ImageOps
import imageio_ffmpeg
os.chdir(Path(__file__).resolve().parent)
ref=Path.home()/'Downloads/Base-Evolution-v01/References'
cache=Path(os.environ['TEMP'])/'BaseEvolutionMotionV1'
def sheet(name,rows,w,h,labels=True):
 im=Image.new('RGB',((w+5)*len(rows[0]),(h+5)*len(rows)), '#10162c')
 for j,row in enumerate(rows):
  for i,p in enumerate(row):
   a=Image.open(p) if isinstance(p,(Path,str)) else p
   a=ImageOps.contain(a,(w,h))
   x=i*(w+5);y=j*(h+5)
   im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2))
   if labels and i==0:
    d=ImageDraw.Draw(im);d.rectangle((x,y,x+63,y+27),fill='#10162c');d.text((x+4,y+2),'LV %02d'%(j+1),font=ImageFont.truetype('arialbd.ttf',17))
 im.save(name,quality=95)
ids=range(1,13)
for n in [1,4,7,10]:
 f=f'{n:02}-{n+2:02}'
 src=Image.open(ref/(f+'.png'))
 h=src.height/3
 rows=[[src.crop((0,j*h,src.width,(j+1)*h)),f'renders/L{n+j:02}.png'] for j in range(3)]
 sheet('qa/Compare'+f+'.jpg',rows,1440,308,False)
 sheet('renders/'+f+'.jpg',[[row[1]] for row in rows],2480,520,False)
sheet('Overview.jpg',[[f'renders/L{i:02}.png'] for i in ids],1450,304)
sheet('Chambers.jpg',[[f'qa/L{i:02}dock{c}.png' for c in range(1,4)] for i in ids],660,322)
sheet('Footprints.jpg',[[f'qa/L{i:02}plan.png' for i in (1,4,7,10)]],740,810,False)
sheet('qa/AllPlans.jpg',[[f'qa/L{j+i:02}plot.png' for i in range(3)] for j in (1,4,7,10)],420,385,False)
sheet('qa/Details.jpg',[[f'qa/L{i:02}{k}.png' for k in ('joint','gate','rear','night')] for i in ids],475,256)
a=json.load(open('../../StaticExports/manifest.json'))
sizes={}
for i in [*range(1,31),*range(36,45)]:
 arr=[v for k,v in a.items() if k.startswith(f'Pet{i}_')]
 if arr:
  sizes[i]=[max(v[1][k]+v[2][k]/2 for v in arr)-min(v[1][k]-v[2][k]/2 for v in arr) for k in [0,2]]
with open('qa/metrics.csv','w') as log:
 print('level,tubes,triangles,material_groups_before_instancing,unique_triangles,max_module_triangles',file=log)
 for i in ids:
  f=Path(f'exports/L{i:02}.json');r=json.loads(f.read_text());m=r['modules']
  assert not r['issues'] and hashlib.sha256(f.with_suffix('.glb').read_bytes()).hexdigest()==r['sha256']
  assert len(r['homes'])==i+2
  for c,l in r['layouts'].items():
   assert sum(k=='Tube' for k,*_ in l)==int(c)
   print(i,c,sum(m[k][0] for k,*_ in l),sum(m[k][1] for k,*_ in l),sum(t for t,*_ in m.values()),max(t for t,*_ in m.values()),sep=',',file=log)
with open('qa/clearance.csv','w') as log:
 print('level,species,scaled_width,scaled_depth,static_grid_fits_with_label_and_lane_margin',file=log)
 for i in ids:
  r=json.load(open(f'exports/L{i:02}.json'));p=r['homes']
  for species,(w,d) in sizes.items():
   scale=(1.1+.18*5)*1.45*1.2
   w,d=w*scale,d*scale
   ok=all(abs(x)+w/2<=30 and abs(x)-w/2>=2 and y-d/2>=-9 and y+d/2+1<=r['depth']-26 for x,y in p)
   ok=ok and all(abs(x-u)>w+1 or abs(y-v)>d+1 for j,(x,y) in enumerate(p) for u,v in p[:j])
   print(i,species,round(w,2),round(d,2),int(ok),sep=',',file=log)
print('largest',max(sizes.items(),key=lambda k:max(k[1])))
if not (cache/'L12015.png').exists():quit()
def encode(name,frames,fps):
 cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','image2pipe','-framerate',str(fps),'-i','-','-vcodec','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','motion/'+name+'.mp4']
 with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
  for f in frames:proc.stdin.write(f.read_bytes())
 assert not proc.returncode
def clips(k):return sorted(cache.glob(k+'*.png'))
encode('Themes',[f for i in ids for f in clips(f'L{i:02}')*2],16)
for name in ('add','expand'):encode(name,clips(name),20)
sheet('qa/Motion.jpg',[[p for p in clips(k)[::len(clips(k))//4]] for k in ['add','expand']+[f'L{i:02}' for i in ids]],345,146,False)
