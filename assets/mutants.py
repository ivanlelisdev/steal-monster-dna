# The shared profile builders and first three species live in trio.py.
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from trio import (bpy,scene,roots,root,joint,loft,plate,stud,blob,leaf,tube,eyes,
                  ink,white,cream,lime,green,olive,mat,out,Vector,sin,cos,pi)
import trio
names="Spriglet,Moss Kong,Clovercap,Skybeak,Bramblehorn,Sunmane,Dune Pup,Sandpinch,Cactuskip,Emberwing,Relic Ram,Pharaoh Rex,Snowcub,Glacier Wolf,Flurry Puff,Aurora Owl,Tuskberg,Icefang,Ashling,Coalclaw,Cinder Imp,Pyro Drake,Basalt Bull,Blaze Rex,Oozelet,Toxin Shark,Spore Orb,Neon Bat,Scrap Rhino,Gamma Rex,Giant Gorilla,Sand Colossus,Frost Titan,Magma Dragon,Toxic Behemoth,Venom Kong,Abyss Drake,Skyfang,Frostwing,Thornclaw".split(',')
ice,sky,navy,gold,fire,red,violet,acid,iron,coal="c5e8ff","58bcfb","233675","ffb127","ff6119","ac2537","883bce","b4f636","677087","392d41"
sides=((-1,"Left"),(1,"Right"))
def start(i,angle=-34):
    root(names[i-1],0,angle)
    joint("Body",(0,0,1.4))
def brow(x,y,z,c):
    for s,_ in sides:plate("Brow",c,(s*x,y,z),(.335,.135,.091),(0,-s*23,0),.044)
def smile(y,z,r):
    blob("Open smile","652334",(0,y,z),(r,.08,r*.71))
    blob("Tongue","fc7266",(0,y-.066,z-r*.23),(.66*r,.031,r*.361))
def horn(c,path):
    tube("Curved horn",c,path,8)
def wings(c,a,style,z=2.12,span=2.5):
    for s,side in sides:
        joint("Wing"+side,(.41*s,.19,z))
        if style=="bat":
            # Closed, tapered membrane panels with a concave trailing edge.
            for j in range(3):
                def arch(t):
                    return (.41+(span-.41)*t,z+1.29*sin(t*pi*.81))
                x0,h0=arch(j/3)
                x1,h1=arch((j+1)/3)
                tube("Leading edge",c,[(s*x0,.21,h0,.132),(s*x1,.21,h1,.132)])
                pts=[]
                for k in range(7):
                    t=.001+.998*k/6
                    x=x0+(x1-x0)*t
                    h=h0+(h1-h0)*t
                    low=z-.599+(j+t)*.084+.371*sin(pi*t)
                    pts.extend([(s*x,.23,h),(s*x,.34,low),(s*x,.43-.08*sin(t*pi),.52*(h+low))])
                faces=[(0,1,2),(18,20,19)]
                for k in range(6):
                    for q in range(3):
                        u=k*3+q
                        v=k*3+(q+1)%3
                        faces.append((u,v,v+3,u+3))
                trio.mesh("Wing web",a,pts,faces,(0,0,0))
                tube("Spar",c,[(s*x1,.214,h1,.112),(s*x1,.33,z-.65+j*.084,.026)])
            horn(cream,[(s*x1,.21,h1,.135),(s*(x1+.126),.22,h1+.266,.016)])
        else:
            for j in range(6):
                length=(span-.31)*(1-.089*j)
                leaf([c,a,white if style=="bird" else gold][j//2],(s*.44,.18-.045*j,z-.063*j),(.276,.146,length),(0,s*(51+12*j),0))
            for j in range(3):
                leaf(c,(s*.43,-.12,z-.09*j),(.248,.125,1.14),(0,s*(54+19*j),0))
            stud(a,(s*.86,-.234,z+.12),.112,(0,s*21,0))
def flower(x,y,z):
    for j in range(6):leaf("ff6392",(x,y,z),(.184,.11,.51),(0,j*60,0))
    blob("Pollen",gold,(x,y-.13,z),(.171,.137,.171))
def mane(c,a,y,z,n=12):
    for j in range(n):
        t=j*360/n
        leaf(c if j%2 else a,(0,y,z),(.4,.213,1.52+.14*(j%2)),(0,t,0))
def paws(c,a,y,h,w,thick,side,s,front,claw=False):
    joint(("" if front else "Rear")+side,(s*w,y,h))
    x=s*w
    lunge=.41 if front and s==1 else 0
    reach=-.25 if front else .24
    loft("Haunch" if not front else "Shoulder",c,(x,y,0),[(h*.37,.235*thick,.22*thick,0,reach),(h*.74,.35*thick,.414*thick,0,0),(h,.371*thick,.425*thick,0,0),(h*1.25,.188*thick,.26*thick,0,0)],.69)
    tube("Shank",c,[(x,y+reach,h*.53,.232*thick),(x,y+reach-lunge,.25+lunge,.193*thick)])
    blob("Paw",a,(x,y+reach-.106-lunge,.186+lunge),(.297*thick,.391*thick,.206),(lunge*46,0,0),.61)
    if claw:
        for k in (-1,0,1):
            horn(cream,[(x+k*.149,y+reach-.32-lunge,.186+lunge,.083),(x+k*.149,y+reach-.561-lunge,.086+lunge,.018)])
    stud(a,(x+s*.36*thick,y,h*.94),.098,(0,0,s*90))
def quad(i,c,a,trim):
    start(i,33 if i in (5,7,9,14,18,38,40) else -37)
    heavy=i in (11,17,23,29,39)
    deer=i in (5,40)
    cat=i in (6,14,18,38)
    short=i in (7,9,13,19)
    h=.66 if i==19 else 1.04 if short else 1.58 if deer else 1.33
    w=.71 if heavy else .49 if not short else .431
    thick=1.36 if heavy else .8 if deer else .93
    z=h+(.97 if deer or i==7 else .31 if short or heavy else .68)
    y=-1.14
    blob("Spine",c,(0,.21,h),(w+.25,1.42,.94 if heavy else .62),(6,0,0),.76)
    blob("Bib",trim,(0,-.57,h+.026),(w+.125,.53,.51))
    tube("Neck",c,[(0,-.52,h,.57),(0,y,z,.455 if deer else .623)])
    if i==7:
        for j in range(2):blob("Scarf",red,(0,-.627,h+.315+j*.164),(.74,.68,.19),(-17,0,0),.65)
    if i in (9,19,23,29,17,39,5,40):
        for j in range(4):
            for s,_ in sides:
                leaf(a,(s*.26,-.5+j*.42,h+(.71 if heavy else .44)),(.38,.176,.98 if heavy else .71),(-61,s*(143 if i in (17,39,5,40) else 54),0))
        if i==9:flower(-.54,.71,1.83)
        if i==29:
            for s,_ in sides:
                plate("Hazard panel",coal,(1*s,.36,h),(.114,.674,.442))
                for j in range(3):plate("Warning stripe",gold,(1.12*s,.033+j*.38,h),(.033,.091,.35),(-24,0,0))
    for s,side in sides:
        for front in (True,False):
            paws(c,trim,-.59 if front else 1,h,w,thick,side,s,front,cat or i in (19,40))
    joint("Tail",(0,1.22,h))
    if i==7:
        tube("Brush",c,[(0,1.16,h,.24),(.27,1.79,h+.46,.44),(.41,1.78,h+1.035,.465)])
        tube("Tip",cream,[(.41,1.78,h+1,.46),(.49,1.47,h+1.33,.277),(.51,1.21,h+1.37,.019)])
    elif i in (6,14,18,19,38):
        tube("Sweep",c,[(0,1.19,h,.268),(.24,1.81,h+.26,.229),(.63,2.37,h+.29,.17),(.84,2.72,h+.8 if i==6 else h-.24,.082)])
        for k in range(3):leaf(a,(.84,2.72,h+.67 if i==6 else h-.15),(.153,.106,.69),(-25 if i==6 else -127,(k-1)*32,0))
    joint("Head",(0,y,z))
    if i==6:mane(fire,gold,y-.33,z,16)
    if i in (14,18,38):mane(white,a,y+.269,z,10)
    blob("Skull",c,(0,y,z),(.866,.781,.788),e=.76)
    if i in (17,39):
        for j in range(-2,3):leaf(ice,(j*.237,y,z+.71),(.34,.139,.87),(117,j*12,0))
        tube("Trunk",c,[(0,-1.73,z,.32),(0,-1.96,z-.61,.236),(0,-2.11,z-1.14,.191),(0,-2.38,z-1.18,.168)])
    else:
        blob("Muzzle",trim if not heavy else c,(0,-1.754,z-.173),(.516,.48,.392))
        blob("Nose",ink,(0,-2.197,z-.052),(.2,.107,.126))
        if i in (6,7,13,14,18,38):smile(-2.167,z-.379,.32 if i==6 else .156)
    eyes(.415,-1.792,z+.149,.209 if short else .149,navy if cat else "7c402a")
    if cat or heavy:brow(.415,-1.907,z+.312,c if i!=14 else white)
    for s,_ in sides:
        if i in (7,9,14,18,38,5,40,13):
            length=1.52 if i in (7,9) else .766
            for col,width,offset in [(c,.405,0),("e28779" if short else a,.228,-.173)]:
                leaf(col,(s*.473,y+offset,z+.412),(width,.203,length*(1+offset)),(0,s*(68 if deer else 27),0))
        if deer:
            tube("Antler","684129",[(s*.452,y,z+.36,.15),(s*.84,y,z+.923,.138),(s*1.52,y,z+1.023,.123),(s*1.64,y,z+1.52,.064),(s*1.44,y,z+1.68,.012)])
            for j in range(3):
                leaf(a,(s*(.64+.37*j),y,z+.78+j*.147),(.154,.092,.547),(0,s*(34-j*36),0))
                horn(red,[(s*(.8+.35*j),y,z+.849+j*.126,.093),(s*(.87+.39*j),y,z+.611+j*.12,.008)])
        if i==11:
            path=[]
            for j in range(18):
                t=j*.38
                r=.78-j*.037
                path.append((s*(1.25+r*sin(t)),y-.19-j*.034,z+r*cos(t),.237-.008*j))
            tube("Ram spiral","c8925a",path)
            for j in range(0,15,3):
                x,p,q,r=path[j]
                stud(cream,(x,p-r,q),r*.53)
        if i in (17,39):
            horn(cream,[(s*.44,-1.79,z-.42,.166),(s*.67,-2.187,z-.873,.15),(s*.97,-2.513,z-.699,.121),(s*1.021,-2.652,z-.29,.082),(s*.951,-2.68,z+.083,.014)])
        if i==18:horn(white,[(s*.341,-2.029,z-.196,.107),(s*.342,-2.195,z-.93,.016)])
        if i==23:horn(fire,[(s*.661,y,z+.221,.268),(s*1.193,y,z+.511,.22),(s*1.014,y,z+1.16,.018)])
        if i==19:
            tube("Smoke stack",coal,[(s*.42,.579,h+.29,.21),(s*.42,.68,h+.71,.17)])
            for k in range(3):blob("Puff",fire if k==0 else "988992",(s*(.42+.11*k),.68+.12*k,h+.794+k*.267),(.237,.214,.243))
    if i==40:
        for s,side in sides:
            trio.pivot=trio.groups[side]
            for k in range(-1,2):
                t=.41 if s>0 else 0
                horn(red,[(s*w+k*.16,-1.02-t,.25+t,.146),(s*w+k*.22,-1.49-t,.046+t,.023)])
    if i==29:horn("d5bfab",[(0,-2.002,z+.063,.319),(0,-2.336,z+.4,.235),(0,-2.463,z+.981,.018)])
    if i in (38,39):wings(navy if i==38 else red,a if i==38 else fire,"bird" if i==38 else "bat",2.05,3.05)
def flyer(i,c,a):
    start(i,23)
    z=1.86
    puff=i==15
    bat=i==28
    blob("Breast",c,(0,0,z),(.861,.69,.839))
    blob("Bib",cream if i==4 else a,(0,-.442,z-.187),(.586,.351,.613))
    if i==4:
        joint("Tail",(0,.25,z))
        for j in range(3):tube("Swallow streamer",[navy,red,sky][j],[(0,.31+j*.095,z-.33,.131),(-.4,.71+j*.14,z-.99,.114),(-1.07,j*.32+.88,.78,.079),(-1.39,j*.38+1.35,.124+j*.301,.012)])
    joint("Head",(0,-.34,z+.25))
    blob("Face",c,(0,-.39,z+.356),(.767,.706,.733))
    if i==16:
        for s,_ in sides:blob("Spectacle",white,(s*.354,-.941,z+.333),(.441,.179,.447))
    eyes(.349,-1.017,z+.411,.237,navy)
    if i in (16,28):brow(.355,-1.167,z+.667,a)
    if i in (4,16):
        horn(gold if i==4 else coal,[(0,-1.026,z+.207,.186),(0,-1.41,z+.056,.036)])
    else:smile(-1.081,z+.066,.219)
    for s,side in sides:
        if bat or i==16:
            leaf(c,(s*.436,-.39,2.51),(.365,.201,1.075),(0,s*27,0))
            leaf(a,(s*.473,-.52,2.64),(.226,.137,.76),(0,s*27,0))
        if puff:
            for j in range(4):blob("Cloud tuft",white,(s*(.47+.234*(j%2)),.03,1.42+j*.33),(.431,.42,.399))
        else:
            joint(side,(s*.274,0,z-.41))
            for j in range(3):horn(ink,[(s*.298,0,1.389,.091),(s*.319+j*.085,-.203,1.024,.09),(s*.319+j*.085,-.372,1.11,.017)])
    wings(c,a,"bat" if bat else "bird",z+.211,1.81 if puff else 2.666)
def arachnid(i,c,a):
    start(i,-19)
    z=1.41 if i==35 else 1.02
    blob("Carapace",c,(0,.24,z),(.99,1.21,.744),e=.725)
    for j in range(3):
        plate("Shell ridge",a if i==20 else c,(0,.22+j*.41,z+.602),(.767,.24,.184),(-14,0,0))
    if i==35:
        for s,_ in sides:
            tube("Tank",acid,[(s*.56,.56,1.87,.48),(s*.56,.56,3.186,.48)],12)
            for h in (1.88,3.15):tube("Seal",ink,[(s*.56,.56,h,.52),(s*.56,.56,h+.184,.52)],12)
            tube("Hose",lime,[(s*.53,.56,3.24,.144),(s*.93,.6,3.677,.122),(s*1.48,.61,3.22,.121),(s*1.28,.413,1.583,.116)])
    joint("Head",(0,-.719,z))
    blob("Visor",coal,(0,-.77,z),(.845,.72,.539),e=.68)
    eyes(.401,-1.353,z+.047,.181,a)
    brow(.394,-1.481,z+.231,c)
    for s,side in sides:
        if i in (10,35):horn(a,[(s*.46,-.929,z+.29,.23),(s*.867,-.83,z+.703,.141),(s*.646,-.7,z+1.129,.018)])
        for j in range(3):
            y=.97-j*.781
            joint(["Rear","Arm",""][j]+side,(s*.74,y,z))
            x=s*(1.78-.19*abs(j-1))
            tube("Coxa",c,[(s*.556,y,z,.221),(x,y,z+.125,.291),(x*1.198,y-.13,.53,.146)])
            horn(coal,[(x*1.17,y-.108,.63,.166),(x*1.21,y-.189,.01,.054)])
            plate("Knee",a,(x,y,z+.081),(.271,.279,.274),(0,s*28,0))
        if i in (8,20):
            blob("Pincer",c,(s*1.434,-1.341,.841),(.58,.664,.596),e=.724)
            for j in (-1,1):
                horn(a,[(s*1.434,-1.69,.84+.29*j,.24),(s*1.341,-2.065,.84+.31*j,.178),(s*1.21,-2.318,.84+.069*j,.018)])
        if i==35:
            horn(acid,[(s*.418,-1.332,z-.11,.137),(s*.361,-1.587,z-.671,.018)])
    if i==10:wings(fire,gold,"flame",1.342,2.56)
    if i==8:scorpion()
def scorpion():
    joint("Tail",(0,.81,1.16))
    path=[]
    for j in range(10):
        t=j*.328
        path.append((1.57*sin(t*.65),.841+1.43*sin(t),1.103+1.45*(1-cos(t)),.258))
    tube("Tail cord",coal,path)
    for j,(x,y,z,r) in enumerate(path):
        blob("Stinger plate",gold if j%2 else "9c4c23",(x,y,z),(.36,.365,.354),e=.588)
    horn(gold,[(*path[-1][:3],.314),(1.416,.231,3.943,.286),(.984,-.324,3.413,.012)])
def drake(i,c,a):
    shark=i==26
    demon=i==21
    start(i,55 if i in (12,26,30) else 33 if i==22 else -54 if i==24 else -31)
    blob("Ribcage",c,(0,.114,1.363),(.88,1.384,.872),(15,0,0))
    blob("Abdomen",cream if i in (12,22,34) else a,(0,-.433,1.239),(.619,.975,.616),(19,0,0))
    if i==21:
        joint("Head",(0,-.455,2.057))
        blob("Imp mask",red,(0,-.49,2.298),(.93,.74,.87))
        eyes(.416,-1.134,2.43,.239,gold)
        brow(.423,-1.313,2.71,coal)
        smile(-1.212,2.008,.352)
        for s,side in sides:
            horn(coal,[(s*.626,-.43,2.677,.31),(s*1.104,-.384,3.093,.221)])
            horn(gold,[(s*1.104,-.384,3.093,.227),(s*.842,-.36,3.656,.013)])
            horn(white,[(s*.206,-1.277,2.106,.065),(s*.177,-1.296,1.981,.013)])
            joint("Arm"+side,(s*.604,-.41,1.656))
            tube("Imp fist",coal,[(s*.58,-.37,1.52,.193),(s*1.219,-.78,1.19,.32)])
            paws(red,coal,.313,1.109,.49,.88,side,s,False,True)
        joint("Tail",(0,1,1.34))
        tube("Wick",red,[(0,.9,1.39,.157),(.244,1.91,1.481,.116),(.513,2.054,2.27,.09)])
        leaf(fire,(.51,2.054,2.18),(.26,.198,.794),(5,19,0))
        return
    if not shark:
        for s,side in sides:
            paws(c,c,.413,1.291,.691,1.18,side,s,False,True)
            joint("Arm"+side,(s*.609,-.519,1.614))
            tube("Forearm",c,[(s*.591,-.534,1.692,.219),(s*.953,-.81,1.343,.211),(s*.879,-1.17,1.153,.181)])
            for j in (-1,1):horn(cream,[(s*.878+j*.084,-1.131,1.168,.108),(s*.878+j*.124,-1.366,.926,.011)])
    if i==21:
        leaf(fire,(.5,3.414,1.43),(.233,.164,.837),(-22,0,0))
    if i in (22,34):wings(c,a,"bat",2.13,3.48 if i==34 else 2.87)
    if i==34:
        for j in range(3):leaf(fire,(0,-1.24,3.12),(.245,.117,1.05),(-41,32*(j-1),0))
    if i in (26,37):
        leaf(a,(0,.333,1.792),(.19,.441,1.221),(-29,0,0))
        for s,side in sides:
            joint("Wing"+side,(s*.514,0,1.39))
            leaf(c,(s*.511,0,1.38),(.411,.118,1.733),(-38,s*126,0))
    joint("Tail",(0,.96,1.086))
    tube("Tapered tail",c,[(0,.76,1.358,.694),(.23,1.685,1.125,.45),(.484,2.354,.984,.288),(.647,3.236,1.309,.147),(.477,3.634,1.683,.025)])
    for j in range(6):
        if i in (26,37):
            if j<2:leaf(a,(.647,3.193,1.347),(.135,.289,1.068),(-47-j*91,0,0))
        elif i==12:
            blob("Lapis band",navy,(j*.125,1.341+j*.396,1.139),(.496-.062*j,.134,.487-.063*j))
        else:leaf(a,(j*.098,.184+j*.464,1.93-j*.185),(.338,.176,1.07-j*.071),(-39,0,0))
    for idx,k in enumerate((-1,1) if i==30 else (0,)):
        x=k*.87
        z=1.651 if shark else 2.66 if not demon else 2.21
        joint("Head" if not idx else "Twin",(x,-.858,z-.422))
        tube("Neck",c,[(0,-.36,1.53,.64),(x,-.708,z,.567)])
        blob("Skull",c,(x,-1.068,z),(.847,.817,.763),e=.723)
        blob("Gape","4c1828",(x,-1.773,z-.229),(.622,.76,.519),(7,0,0))
        blob("Lower jaw",a if shark or i in (30,37) else cream,(x,-1.795,z-.573),(.666,.963,.219),(13,0,0),.651)
        blob("Tongue","f46369",(x,-2.216,z-.444),(.433,.495,.133),(12,0,0))
        blob("Snout",c,(x,-1.891,z+.243),(.744,.938,.337),(-5,0,0),.73)
        for s,_ in sides:
            blob("Sclera",gold if i!=30 else lime,(x+s*.711,-1.597,z+.471),(.202,.184,.219),gloss=True)
            blob("Slit",ink,(x+s*.77,-1.761,z+.454),(.071,.068,.171))
            plate("Brow",c,(x+s*.687,-1.654+.034*k,z+.692),(.285,.176,.08),(0,-s*19,0))
            blob("Nostril",ink,(x+s*.294,-2.734,z+.361),(.074,.065,.086))
            for j in range(5):
                y=-2.686+.228*j
                dx=s*(.215+.347*sin(j*.52))
                horn(cream,[(x+dx,y,z+.133,.103),(x+dx,y,z-.126-(j%2)*.105,.012)])
                horn(white,[(x+dx,y+.035,z-.561+.044*j,.083),(x+dx,y+.035,z-.414+.047*j,.012)])
            if i==12:
                for j in range(6):
                    plate("Nemes",navy if j%2 else gold,(s*(.66+j*.067),-1.014,z+.686-j*.243),(.281,.624,.138),(0,s*16,0))
            if i in (21,22,34,37):
                horn(a,[(s*.503,-1.216,z+.397,.247),(s*.881,-.786,z+.882,.163),(s*.683,-.336,z+1.106,.012)])
def ooze(i):
    start(i,19)
    if i==25:
        loft("Slime",green,(0,0,0),[(.028,1.54,1.27,0,0),(.154,1.67,1.49,0,0),(.431,1.086,1,0,0),(1.264,.768,.677,0,-.312),(1.684,.476,.452,0,-.378)],.941,21,smooth=True)
        joint("Head",(0,-.41,1.43))
        blob("Lip",green,(0,-.456,1.289),(.718,.674,.559))
        for s,_ in sides:
            tube("Eye stalk",lime,[(s*.307,-.46,1.446,.155),(s*.691,-.49,2.363,.104)])
            blob("Pod",lime,(s*.691,-.493,2.369),(.414,.406,.409))
        eyes(.692,-.751,2.392,.292,olive)
        smile(-1.101,1.309,.336)
    else:
        joint("Head",(0,0,1.725))
        blob("Spore",coal,(0,0,1.769),(.846,.69,.76))
        eyes(.344,-.609,1.72,.211,acid)
        loft("Toadstool",violet,(0,0,0),[(1.979,1.536,1.383,0,0),(2.194,1.44,1.288,0,0),(2.749,.888,.781,0,0),(2.908,.463,.411,0,0)],.941,16)
        for j in range(9):
            t=2*pi*j/9
            blob("Cap spot","c176fc",(1.223*sin(t),-1.122*cos(t),2.453),(.179,.174,.174),e=.612)
            joint("Tendril"+str(j),(0,0,1.455))
            tube("Tendril",violet,[(.456*sin(t),.456*cos(t),1.478,.131),(.89*sin(t),.89*cos(t),.678,.101),(.691*sin(t),.691*cos(t),.214,.047)])
def guardian(i,c,a):
    root(names[i-1],0,25)
    source=roots[1]
    for group in source.children:
        joint(group.name.split(".")[-1],group.location)
        for o in group.children:
            k=o.name.split(".")[0]
            if k=="Folded leaf" and i in (32,33):continue
            copy=o.copy()
            copy.data=o.data.copy()
            scene.collection.objects.link(copy)
            copy.parent=trio.pivot
            col=o.data.materials[0].name
            if col in (trio.fur,trio.shadow,"513736"):
                copy.data.materials[0]=mat(c)
            elif col in (green,lime,olive):copy.data.materials[0]=mat(a)
    if i==36:scorpion()
    joint("Back",(0,0,2.63))
    if i==32:
        for j in range(-5,6):
            t=j*pi/11
            plate("Sun ray",gold,(1.353*sin(t),.041,2.49+1.353*cos(t)),(.202,.221,.549),(0,j*180/11,0))
    if i==33:
        for j in range(-3,4):leaf(white,(j*.154,-1.663,2.283),(.217,.137,.983-.109*abs(j)),(155,j*-13,0))
    for s,side in sides:
        if i==31:
            for j in range(3):plate("Pauldron","8340b8",(s*(1.241+j*.176),-.266+j*.081,2.731-j*.207),(.443,.675,.154),(0,s*(24+j*9),0))
        if i==33:
            for j in range(4):horn(sky,[(s*1.263,-.22,2.361,.324),(s*(1.083+j*.431),-.23,3.87-j*.329,.016)])
        if i==32:
            plate("Sandstone",cream,(s*1.34,-.186,2.416),(.553,.764,.409),(0,s*21,0),.159)
            stud("1acace",(s*1.34,-.961,2.416),.171,(0,45,0))
for i,colors in {
5:("844f36",green,cream),6:(gold,fire,cream),7:("ecaa51",red,cream),9:(green,lime,cream),
11:("bc8c5e","50bfcb","836040"),13:("edf4ff",ice,sky),14:("99caed",sky,white),
17:("734033",ice,"b4cee0"),18:(ice,navy,white),19:("553643",fire,coal),
23:(coal,fire,ink),29:(iron,gold,coal),38:(ice,sky,white),39:("77422e",ice,"bf8673"),40:("75482c",red,cream)
}.items():quad(i,*colors)
for i,colors in {4:(navy,red),15:(white,ice),16:(navy,"48e4c8"),28:("45216c","ef46b1")}.items():flyer(i,*colors)
for i,colors in {8:("844126",gold),10:(coal,fire),20:("95332e",fire),35:("64388c",acid)}.items():arachnid(i,*colors)
for i,colors in {12:(gold,navy),21:(red,gold),22:(red,fire),24:("902b37",fire),26:("7333ad",acid),30:(coal,"d643ff"),34:("57202e",fire),37:("462664",acid)}.items():drake(i,*colors)
for i in (25,27):ooze(i)
for i,colors in {31:("59288a",lime),32:("c98e4d","f8c26a"),33:("7db3de",ice),36:("573828",green)}.items():guardian(i,*colors)
assert sorted(o.name for o in roots)==sorted(names)
roots.sort(key=lambda o:names.index(o.name))
bpy.context.view_layer.update()
def bounds(o):
    vs=[m.matrix_world @ Vector(v) for m in o.children_recursive if m.type=="MESH" for v in m.bound_box]
    return [(min(v[k] for v in vs),max(v[k] for v in vs)) for k in range(3)]
for j,o in enumerate(roots):
    o["species"]=j+1
    x,y,z=bounds(o)
    scale=min(5.71/(x[1]-x[0]),4.27/(z[1]-z[0]))
    o.scale=(scale,)*3
    o.location=((j%5-2)*6.2-(sum(x)/2-o.location.x)*scale,0,(3.5-j//5)*5.17-1.96-z[0]*scale)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
for area in bpy.context.screen.areas:
    if area.type=="VIEW_3D":
        view=area.spaces.active
        view.overlay.show_overlays=False
        view.shading.color_type="MATERIAL"
        view.region_3d.view_distance=31
        view.region_3d.view_rotation=Vector((0,26,-4)).to_track_quat("-Z","Y")
        view.region_3d.view_perspective="ORTHO"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"Mutants.blend"),compress=True)
bpy.ops.export_scene.gltf(filepath=str(out/"Mutants.glb"),export_apply=True)
scene.world=bpy.data.worlds.new("Studio")
scene.world.color=(.72,.81,.95)
scene.view_settings.look="AgX - Medium High Contrast"
for pos,en in [((-6,-7,9),4.6),((5,-5,3),1.45),((3,4,6),2.75)]:
    bpy.ops.object.light_add(type="SUN",location=pos)
    light=bpy.context.object
    light.data.energy=en
    light.data.angle=.35
    light.rotation_euler=(-Vector(pos)).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(0,-60,10))
cam=scene.camera=bpy.context.object
cam.rotation_euler=(-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"
cam.data.ortho_scale=42
scene.render.engine="CYCLES"
scene.cycles.samples=4
scene.render.threads_mode="FIXED"
scene.render.threads=6
scene.render.resolution_x=1800
scene.render.resolution_y=2400
scene.render.filepath=str(out/"Mutants.png")
bpy.ops.render.render(write_still=True)
