"""Five continuous toy landscapes in Roblox coordinates for the map generator."""
from math import cos, sin, radians
from random import Random


def _place(box, group, x, y, z, scale):
    def part(dx, dy, dz, w, h, d, color, **kwargs):
        box(group, x+dx*scale, y+dy*scale, z+dz*scale, w*scale, h*scale, d*scale, color, **kwargs)
    return part


def oak(box, group, x, y, z, scale):
    p = _place(box, group, x, y, z, scale)
    bark = '83442b'
    p(0, 4, 0, 2.4, 8.3, 2.3, bark, ry=10, rz=-4)
    for i in (-1, 1):
        p(i*1.3, .8, 0, 1.6, 2.4, 2.2, '683728', rz=i*36)
        p(0, .65, i*1.25, 1.6, 2, 1.8, bark, rx=-i*33)
        p(i*1.7, 6.3+i*.65, 0, 1.5, 5, 1.35, 'a4542b', rz=-i*44)
    p(.25, 3.7, 1.15, .8, 1.2, .26, '582b22', rz=15)
    for dx, dy, dz, w, a, shade, leaf in (
        (0,9,-1,9,8,'177b50','36bc45'), (-4,8.8,0,5.9,-12,'178746','54c936'),
        (4,10,0,6.4,17,'25923b','67d633'), (0,10.1,3,6,-8,'159145','40bf32'),
        (-1,12.7,-.6,7.7,9,'28a338','7bde2d'), (-1.6,15,-1,4.4,-6,'7bde2d','aff136')):
        p(dx,dy-.55,dz,w,2.65,w*.78,shade,ry=a)
        p(dx,dy+.8,dz,w*.97,2.3,w*.76,leaf,ry=a,material='studs')
    for dx,dy,dz in ((-4,8,2.5),(1,9,5.2),(4,9,2.6),(-6.5,8.2,-1),(3,9,-2.8)):
        p(dx,dy,dz,1.12,1.1,1.12,'ee3743',ry=18,rz=-7)
        p(dx+.2,dy+.65,dz,.76,.28,.55,'ace430',rz=23)
        p(dx-.2,dy+.18,dz+.6,.25,.26,.12,'ffb594')


def _spruce(p):
    p(0,5,0,2.5,10,2.5,'584055')
    for n in range(4):
        w = 11-2.3*n
        p(0,5+n*3,0,w,2.8,w,'185370',ry=18*n)
        p(0,6.3+n*3,0,w*.9,1.8,w*.9,'dcfcff',ry=18*n,material='studs')
        p(0,7.3+n*3,0,w*.7,1,w*.7,'f8ffff',ry=18*n)
    p(0,17,0,1.5,2,1.5,'ffffff')


def _oasis(p):
    for d,h,c in [(21,.11,'ffe098'),(18,.18,'26c7cb'),(15,.24,'0a99cb')]:
        p(0,h,0,.1,d,d,c,rz=90,shape='cylinder')
    for i in range(4):
        p(-3+i*1.7,.33,3-i,2,.12,.3,'bcffff')
    for side in (-1,1):
        for j in range(6):
            p(side*(8-.35*j),1.3+j*2,-3,1.6,2.3,1.7,'a14c2c',rz=side*10)
            p(side*(8-.35*j),2.25+j*2,-3,1.82,.4,1.95,'eb9652')
        for k in range(7):
            a=360*k/7+side*6
            for t,y,w,c in ((2,13,2.6,'11975d'),(4.7,13.1,2,'37cc49'),(6.5,11.7,1.5,'97df27')):
                p(side*6+t*cos(radians(a)),y,-3+t*sin(radians(a)),3,.85,w,c,ry=-a,rz=25 if t==2 else -32,material='studs')
        for j in range(3):
            p(side*6+j-1,11.9-j%2, -2,1.35,1.5,1.35,'9b492b',shape='ball')


def _cactus(p):
    p(0,5,0,3.2,10,3,'129568',material='studs')
    p(0,10,0,2.5,1,2.5,'45bf65')
    for s in (-1,1):
        p(s*2.4,5+s,0,3,2,2.1,'219355')
        p(s*3.6,6.5+s,0,2.1,4,2.1,'3abb56')
        p(s*3.6,8.6+s,0,1.7,.5,1.7,'92dc54')
        p(s*.85,5,1.5,.3,9.7,.3,'87db57')
        for k in range(3):
            p(s*1.7,k*3+2,.75,.7,.3,.3,'fff6bb',rz=30*s)
    for a in (0,90):
        p(0,10.85,0,2.6,.9,1,'ff4587',ry=a)
    p(0,11.4,0,1,.7,1,'ffdb3e')


def _crystal(p, dark, mid, light):
    for x,z,h,a in ((-2,0,6,23),(2,1,5,-26),(0,-1,10,-4)):
        for side in (-1,1):
            p(x+side*.7,h/2,z,1.4,h,2.7,mid if side==1 else dark,rz=a)
        ox=x-sin(radians(a))*h/2
        oy=(1+cos(radians(a)))*h/2
        p(ox,oy+.8,z,2,2,2.5,light,rz=45+a)
        p(x-.42,h/2+.3,z+1.37,.35,h*.75,.1,light,rz=a,material='glow')


def _fungus(p):
    p(0,3,0,2.4,6,2.5,'c8ec91',rz=-7)
    p(0,2,1.25,1.65,1.15,.2,'361f50')
    for s in (-1,1):
        p(s*.45,2,1.4,.32,.68,.3,'c9ff34',material='glow')
    p(.4,6,0,9,.6,8,'a5ff28',material='glow')
    for i,c in enumerate(('8537bf','be4be8','ff65f6')):
        p(.4,7.2+i*1.8,0,10-2.7*i,1.8,9-2.7*i,c,material='studs')
    for x,y,z in ((3,8.1,2),(-2,8.1,3.7),(2,10,2.7),(-4,7,1),(-2,7,4.5)):
        p(x,y,z,1.4,1,1.2,'fff6e0',ry=12)


def _totem(p):
    # Moss temple with a carved fanged monkey mask.
    for i in range(3):
        p(0,1+i*2,0,23-3*i,2,15-2*i,'48766c',material='studs')
    p(0,12,0,15,12,9,'39736b')
    p(0,10,4,10,6,4,'79b09c')
    p(0,8.5,6,8,2,.45,'203c49')
    for s in (-1,1):
        p(s*8,13,0,3,5,5,'739e7f')
        p(s*4,14,4.6,5,3,1,'223e40')
        p(s*3.5,14,5.2,1.8,1.8,.5,'ffde45',material='glow')
        p(s*4,16,5,6,1.5,1.5,'91cb7b',rz=s*14)
        p(s*1.3,11,6,1,1,.6,'2c5352')
        p(s*3,8,6.4,1.2,2.2,1,'fff1bc')
        p(s*6,14,4.8,1,3,.5,'ffc432')
        for k in range(3):
            p(s*(7-k),18-k*.6,5,1.3,3+k,1,'4cac41',material='studs')
    p(0,19,0,18,2,12,'6fc83b',material='studs')
    for i in (-1,0,1):
        p(i*4,21,0,3,3-abs(i),4,'f8b728')
    p(0,21,2.1,2,2,.7,'16f7db',rz=45)


def _sphinx(p):
    for i in range(4):
        p(0,1+i*2,0,26-i*3,2,20-i*2,'ed9846' if i%2 else 'ffc76b',material='studs')
    p(0,14,0,12,12,10,'e79139')
    p(0,15,4,9,9,5,'ffbf50')
    for s in (-1,1):
        for i in range(6):
            p(s*6,9+i*2,4,3.5,2,5,'185489' if i%2 else 'ffc72d')
        p(s*3,16,6.6,3,1,.5,'162f50',rz=s*12)
        p(s*2.5,15.85,6.95,.7,.8,.35,'60fdf3',material='glow')
        p(s*4,21,0,3,6,4,'162f50',rz=-15*s)
        p(s*4.5,22,2,1.3,3,.25,'ffd739',rz=-15*s)
        p(s*4.5,9,7,4,2,7,'ffbc47')
    p(0,14,7.5,2,3,2,'e78a29')
    p(0,12,6.6,4,.6,.4,'823d37')
    p(0,10,6,2,4,2,'185489')
    p(0,19,5,11,1.5,4,'ffdf3f')
    p(0,19.4,7,2.5,2.5,1,'15dfdd',rz=45)


def _castle(p):
    for s in (-1,1):
        x=s*7
        p(x,11,0,6,22,9,'7ab9ef',material='studs')
        for i in range(3):
            p(x,5+i*7,4.5,2,4,.5,'1c508f')
            p(x,6+i*7,4.9,.5,2,.5,'9cfbff',material='glow')
            p(x,21+i*2,0,8-i*2,2,10-i*2,'ecfdff' if i==0 else '4383eb')
        p(x,27,0,2,4,3,'7ff6ff',rz=6)
        p(x,30,0,1,3,1,'fffaff')
    p(0,9,0,12,18,7,'3b75b7')
    p(0,7,4,8,14,1,'234790')
    p(0,16,4,6,6,1,'d1ffff',rz=45)
    p(0,16,5,4,4,1,'28eaff',rz=45,material='glow')
    for i in range(3):
        p(0,i*.5+.25,9-i*2,12,.5,2,'eeffff')


def _forge(p):
    for i in range(6):
        p(0,i*3+1.5,0,24-3*i,3,22-3*i,'3f2a48' if i%2 else '552f43',material='studs')
        p(0,i*3+2,11-1.5*i,4,4,2,'ff5115',material='glow')
        p(0,i*3+2,12.1-1.5*i,1.6,4,.4,'ffb72a',material='glow')
    p(0,18,0,8,1,8,'ff7412',material='glow')
    for j in range(7):
        p((j%3-1)*2,20+j*1.25,j%2*4-2,1.6,1.6,1.6,'ff9c25',rz=j*21,material='glow')
    for s in (-1,1):
        p(s*10,11,-3,5,24,5,'281f3d',rz=s*15)
        p(s*7,23,-3,4,4,4,'ff5538',rz=45)


def _reactor(p):
    for s in (-1,1):
        p(s*8,11,0,4,22,6,'333049')
        p(s*8,10,3,1,16,1,'aaff24',material='glow')
        for i in range(4):
            p(s*8,16+i*1.6,0,5,.8,7,'847baf')
    for y in (2,20):
        p(0,y,0,3,18,18,'31274b',rz=90,shape='cylinder')
        p(0,y+1,0,1.3,18.3,18.3,'f1a31e',rz=90,shape='cylinder')
    p(0,11,0,16,13,13,'7dea35',rz=90,shape='cylinder',material='glass')
    p(0,11,0,14,8,8,'aeff28',rz=90,shape='cylinder',material='glow')
    p(0,11,7,1,8,8,'261d35',ry=90,shape='cylinder')
    p(0,11,7.65,.5,2,2,'fbdd24',ry=90,shape='cylinder')
    for a in (0,120,240):
        p(-2.5*sin(radians(a)),11+2.5*cos(radians(a)),7.65,2.3,1.9,.5,'ffda20',rz=a)
    for i in range(4):
        p(i%2*3-2,24+i*3,i%3,3,3,3,'8cfd37',shape='ball',material='glass')


def build(box):
    rng = Random(671)
    palettes = (
        ('8a4f33','b8733e','54b930','9ee335','a6e84a'),
        ('bc5836','ed8946','ffb360','ffdb80','f3b357'),
        ('4365b9','4d9adb','9ee6ff','f6ffff','b3e5ff'),
        ('281e3a','49324b','73344d','ff5c21','36243e'),
        ('27223e','47365e','457746','adf433','85ae32'))
    for i, (base, rim, shelf, top, trail) in enumerate(palettes):
        group = 'Zone'+str(i+1)
        start = -120*i
        def place(x,y,z,s=1):
            return _place(box,group,x,y,start+z,s)
        for side in (-1,1):
            # Broken strata hide straight wall seams and add a skyline.
            for j in range(10):
                z=-6-12*j
                h=rng.randint(25,39)
                depth=rng.randint(6,12)
                p=place(side*(66-depth/2),0,z)
                p(0,h/2,0,depth,h,12,base if j%2 else rim,material='studs')
                p(0,h-5,0,depth+1,2,12,rim)
                p(0,h,0,depth+2,2,12.1,shelf)
                p(0,h+1.4,0,depth+2,.9,12.1,top,material='studs')
                if i in (3,4) and j%3==1:
                    p(-side*(depth/2+1),h/2,0,1,h,2,top,material='glow')
                if i==0 and j==(2 if side==-1 else 5):
                    fall=place(side*51,0,z)
                    for k in range(-2,3):
                        fall(side*5,h/2,k*2,9,h+3,2.05,'36bcff' if k%2 else '61e9ff')
                        fall(0,h*.54,k*2,.3,h*(.45+.1*k),.45,'cefcff')
                        fall(-side*2,1,k*2,4,2.8,3,'e0ffff',shape='ball')
                    for n in range(3):
                        fall(-side*5,.17+n*.1,0,.15,19-3*n,19-3*n,('b3fffe','3ae7f1','16a7f9')[n],rz=90,shape='cylinder')
                low=rng.randint(2,8)
                p(-side*4,low/2,0,depth+3,low,11.9,rim,material='studs')
                p(-side*4,low,0,depth+4,1,11.9,shelf,material='studs')
                if j%3==1:
                    cap=place(side*61,h+1.7,z,1)
                    if i==0:
                        oak(box,group,side*61,h+1.7,start+z,.82)
                    elif i==2:
                        _spruce(cap)
                    elif i==1:
                        for n in range(3):
                            cap(0,2+4*n,0,8-n*2,4,9-n*2,rim if n!=1 else top)
                    else:
                        _crystal(cap,base,rim,top)
            index = 2 if side==-1 else 4
            for j in range(6):
                z=-12-j*19
                x=side*rng.randint(39,47)
                p=place(x,0,z,rng.uniform(.75,1.25))
                if j==index:
                    ( _totem,_sphinx,_castle,_forge,_reactor )[i](place(side*45,0,z))
                elif i==0 and j==(1 if side==-1 else 3):
                    continue
                elif i==0:
                    oak(box,group,x,0,start+z,rng.uniform(.85,1.26))
                elif i==1 and j==(4 if side==-1 else 1):
                    _oasis(place(side*43,0,z))
                elif i==1:
                    _cactus(p)
                elif i==2 and j%2:
                    _spruce(p)
                elif i==4 and j%2:
                    _fungus(p)
                else:
                    _crystal(p,rim,shelf,top)
            for j in range(9):
                z=-7-j*13
                p=place(side*rng.randint(32,37),0,z,rng.uniform(.72,1.14))
                for k in (-1,0,1):
                    p(k*2,.65,0,2.3,1.7-abs(k)*.5,2.4,shelf if k else rim,ry=18*k)
                if i==0:
                    for k in (-1,1):
                        p(k,2,0,.3,1.9,.3,'2d9c4a',rz=k*15)
                        p(k*.8,3,0,1.4,.6,1.4,'fff5d4' if k==1 else 'ff7083',ry=32)
                        p(k*.8,3.35,0,.6,.35,.6,'ffba20')
                elif i==1:
                    for k in (-1,0,1):
                        p(k,2,.5,.68,2.8,.6,'72ca52',rz=-k*37)
                elif i==2:
                    p(0,1.6,0,3.8,.7,2.8,top,material='studs')
                else:
                    p(0,.1,0,6,.2,5,top,material='glow')
                    p(-side*3,.1,2,3,.2,3,top,material='glow')
                for k in range(3):
                    p(-side*(6+k*2),.07,k*1.3,2+k,.1,2,trail,ry=12*k,material='studs')
