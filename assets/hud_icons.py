"""Bake the HUD sprite sheet with resvg-py, Pillow and zstandard."""
from pathlib import Path
from base64 import b64encode
from io import BytesIO
import resvg_py, zstandard
from PIL import Image
from math import cos,sin,pi

ink='13152e'
white='fffdf2'
gold='ffce20'
red='ff3956'
def path(d,c=white,w=5,stroke=ink):
    return f'<path d="{d}" fill="{c if c=="none" else "#"+c}" stroke="#{stroke}" stroke-width="{w}"/>'
def dot(x,y,r,c,w=0):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="#{c}" stroke="#{ink}" stroke-width="{w}"/>'
def rect(x,y,w,h,c,r=4,s=5):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="#{c}" stroke="#{ink}" stroke-width="{s}"/>'
def tilt(a,shape):
    return f'<g transform="rotate({a} 50 50)">{shape}</g>'
def star(x,y,r,c=gold,w=3):
    return path('M'+' '.join(f'{x+sin(i*pi/5)*r*(.5 if i%2 else 1):.2f},{y-cos(i*pi/5)*r*(.5 if i%2 else 1):.2f}' for i in range(10))+'Z',c,w)
def shine(d):
    return path(d,'none',4,white)
icons={}
icons['Shop']=rect(16,33,68,56,'ffac33',6)+rect(24,54,25,23,'53e7ff',3,4)+rect(57,53,18,36,'97402e',3,4)+dot(63,71,2,gold)+path('M9 35L20 13H80L91 35V40Q82 55 70 42Q60 55 50 42Q40 55 30 42Q19 55 9 40Z',red)+path('M30 40L36 15H45L42 40Q36 48 30 40 M58 40L55 15H64L70 40Q64 48 58 40',white,0)+shine('M24 60h13')
icons['Index']=tilt(-11,rect(17,11,66,79,'216afa',8)+rect(17,72,66,18,white,8)+path('M30 14V68','none',4)+path('M59 79V94L68 88L76 94V79',red,3)+path('M43 53Q55 30 69 53Q75 68 56 62Q37 68 43 53Z',gold,3)+''.join(dot(x,y,5,gold,2) for x,y in [(41,39),(50,29),(62,29),(71,39)]))
icons['Slow']=path('M14 69Q22 66 48 65L64 57Q62 33 80 33Q99 34 94 52Q92 60 82 61Q74 82 51 82H17Q4 81 6 74Z','9aed46')+dot(83,45,4,ink)+dot(84,44,1,white)+dot(39,47,29,'ff8530',5)+path('M19 59Q7 34 33 26Q61 20 60 46Q59 67 38 63Q24 60 30 46Q35 36 44 43','none',5)+shine('M21 36Q25 27 35 26')
icons['DNA']=tilt(39,path('M50 76V99','none',5)+rect(37,12,26,69,'c9faff',6)+rect(34,32,32,44,'22e5dc',5)+rect(30,4,40,14,red,4)+rect(27,25,46,9,white,3,4)+path('M39 44H49M39 55H46M39 66H49','none',3)+shine('M58 40V63')+rect(43,76,14,9,'62aaf6',2,4))
icons['Creatures']=path('M50 33Q51 18 44 12M50 28Q51 15 59 12','none',5)+path('M48 19Q27 23 25 5Q42 2 48 19M52 18Q55 1 75 5Q70 22 52 18Z','90f442',4)+path('M21 47Q3 36 6 56L14 68M79 47Q97 36 94 56L86 68','ff8887',4)+path('M14 58Q14 28 50 28Q86 28 86 58Q94 91 50 93Q6 91 14 58Z','ff9990')+path('M10 49Q13 23 50 23Q87 23 90 49Q55 39 10 49Z','aa562f')+rect(9,41,82,10,'803c29',5,4)+shine('M25 35L35 31')+''.join(dot(x,62,6,ink)+dot(x-1,60,2,white) for x in (28,72))+path('M36 81Q21 87 22 69L36 76M64 81Q79 87 78 69L64 76',white,3)+rect(32,65,36,21,'ff5873',10,4)+dot(43,75,3,ink)+dot(57,75,3,ink)
icons['Inventory']=rect(38,7,24,23,'ffb33e',8)+rect(9,51,82,33,'ac492e',7)+rect(17,17,66,74,'ff9924',17)+rect(26,54,48,29,'ed572a',7,4)+path('M29 64H71','none',4)+rect(54,61,8,12,gold,2,3)+star(50,36,14)+shine('M26 39Q26 29 33 27')
icons['Daily']=tilt(9,path('M50 34C-6 36 23 -17 50 28C77 -17 106 36 50 34Z',gold)+rect(15,39,70,49,red,4)+rect(9,30,82,19,'ff5979',4)+rect(40,30,20,58,gold,1,4)+dot(50,28,10,gold,4)+shine('M21 56V70M45 38V53'))
icons['Events']=path('M26 23H7Q8 56 38 55M74 23H93Q92 56 62 55','ff9f14')+rect(42,57,16,26,'ff9f14')+path('M22 14H78Q79 65 50 65Q21 65 22 14Z',gold)+rect(18,9,64,11,'fff36a',4,4)+rect(24,77,52,14,'af4831')+rect(35,80,30,7,gold,2,0)+star(50,40,16,'fff7a1',3)+shine('M30 26L32 40')
gear=[]
for i in range(8):
    for a,r in [(-.38,33),(-.21,33),(-.16,44),(.16,44),(.21,33)]:
        t=i*pi/4+a
        gear.append(f'{50+r*cos(t):.2f},{50+r*sin(t):.2f}')
icons['Settings']=path('M'+' '.join(gear)+'Z','d7f3ff')+dot(50,50,24,'82b5fc',3)+dot(50,50,15,'2152b3',5)+shine('M31 33L39 28')
icons['Cash']=tilt(-14,rect(7,34,86,46,'1faf62')+rect(7,23,86,46,'50f387')+rect(15,30,70,32,'1ec071',5,3)+dot(27,46,4,white)+dot(73,46,4,white)+rect(39,22,22,54,gold,2,4))+dot(73,70,20,gold,4)+star(73,70,13,'fff999',2)
sheet=Image.new('RGBA',(960,384))
for i,(key,art) in enumerate(icons.items()):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="192" height="192" viewBox="-4 -4 108 108" stroke-linecap="round" stroke-linejoin="round">{art}</svg>'
    tile=Image.open(BytesIO(resvg_py.svg_to_bytes(svg_string=svg)))
    sheet.paste(tile,(i%5*192,i//5*192))
assert len(icons)==10
out=Path(__file__).resolve().parents[1]/'client'/'HudAtlas.txt'
out.write_bytes(b64encode(zstandard.ZstdCompressor().compress(sheet.tobytes())))
