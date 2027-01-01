"""Composite the isolated Cycles motion passes over the locked V03 render."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe
import subprocess,tempfile,os
os.chdir(Path(__file__).resolve().parent)
temp=Path(tempfile.gettempdir())/'BaseV04Motion'
ff=get_ffmpeg_exe()
def encode(*args):
    subprocess.run([ff,'-loglevel','error','-y',*args],check=True)

sheet=Image.new('RGB',(2600,1680),'#10172a')
font=ImageFont.truetype('arialbd.ttf',27)
for n in range(1,13):
    im=Image.open(f'L{n:02}.png')
    assert im.size==(2600,536)
    x=((n-1)%2)*1300;y=(n-1)//2*280
    sheet.paste(im.resize((1294,266),Image.Resampling.LANCZOS),(x,y))
    d=ImageDraw.Draw(sheet);d.rectangle((x,y,x+53,y+36),fill='#10172a');d.text((x+10,y+2),f'{n:02}',font=font)
    assert (temp/f'{n:02}_0001.png').stat().st_mtime>Path(f'L{n:02}.blend').stat().st_mtime,n
    encode('-framerate','24','-start_number','1','-i',str(temp/f'{n:02}_%04d.png'),'-loop','1','-framerate','24','-i',f'../v03/L{n:02}.png',
           '-filter_complex','[1:v]scale=1600:330,format=gbrp[plate];[0:v]format=gbrp[fx];[plate][fx]blend=all_mode=screen:shortest=1,format=yuv420p',
           '-frames:v','48','-c:v','libx264','-crf','14',str(temp/f'{n}.mp4'))
sheet.save('Review.jpg',quality=96,subsampling=0)
with (temp/'list.txt').open('w') as playlist:
    for n in range(1,13,3):
        name=f'{n:02}-{n+2:02}.mp4'
        encode('-i',str(temp/f'{n}.mp4'),'-i',str(temp/f'{n+1}.mp4'),'-i',str(temp/f'{n+2}.mp4'),'-filter_complex','vstack=inputs=3','-c:v','libx264','-crf','15',str(temp/name))
        for _ in range(3):print("file '"+name+"'",file=playlist)
encode('-f','concat','-i',str(temp/'list.txt'),'-c','copy','-movflags','+faststart','Motion.mp4')
