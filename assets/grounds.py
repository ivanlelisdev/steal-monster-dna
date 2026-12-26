"""Plaza, outdoor research labs and connected course, all in studs."""
from math import cos,sin,radians,pi
from random import Random

navy='1a3052'
steel='34547b'
white='f3fbff'
lemon='ffce3c'
amber='ee7726'
mint='29edce'
blue='1a8ccc'
teal='087e92'
sky='73eaff'
bark='663930'
wood='c0763b'
leaf='61bc38'

def build(b,oak):
    random=Random(115)
    def lawn(g,x,z,w,d,base,tint,tile):
        b(g,x,-2,z,w,4,d,base,material='studs',solid=True)
        for i in range(w//tile):
            for j in range(i%2,d//tile,2):
                b(g,x-w/2+(i+.5)*tile,.009,z-d/2+(j+.5)*tile,tile,.045,tile,tint,material='studs')

    for i,(base,tint,rock,trim) in enumerate([
        ('68ce41','77da48','b37144','58bb41'),('f7c571','ffcf7b','bd633e','e89348'),
        ('c3eaff','d2f4ff','497eaf','97ecff'),('493950','514056','30243c','cb4630'),
        ('625479','6a5983','352d49','86c638')]):
        g='Zone'+str(i+1)
        z=-60-120*i
        lawn(g,0,z,140,120,base,tint,10)
        for s in (-1,1):
            b(g,s*68,11,z,4,24,120,rock,material='studs',solid=True)
            b(g,s*68,23,z,4.5,1.5,120,trim,material='studs')
        if i==4:
            b(g,0,11,-599,140,24,2,rock,solid=True)
            for j in range(-6,7):
                h=19+(6-abs(j))*3
                b(g,j*10,h/2,-596,9,h,5,navy)
                b(g,j*10,h-3,-593,7,1,1,trim,material='glow')
                b(g,j*10,h-6,-593,3,3,1,trim,rz=45)
    def disc(g,x,y,z,diam,h,c,material='plastic'):
        b(g,x,y,z,h,diam,diam,c,rz=90,shape='cylinder',material=material)
    def flower(g,x,z,c,size):
        for k in range(5):
            a=radians(k*72)
            b(g,x+size*.54*cos(a),1.32,z+size*.54*sin(a),size*.78,.45,size*.78,c,ry=k*72,shape='ball')
        b(g,x,1.55,z,size*.72,.5,size*.72,lemon,shape='ball')
    def hedge(g,x,z):
        b(g,x,.4,z,9,.8,3.4,'27755a')
        for k in range(-2,3):
            b(g,x+1.7*k,.83,z,1.9,random.uniform(.65,1.0),2.6,random.choice(['49bd59','63cc39','37964a']),ry=k*6,material='studs')
        for k in (-3,0,3):
            flower(g,x+k,z-.85,random.choice(['ff7691','feeff5','f69042']),.95)
    def lamp(g,x,z):
        for y,d,h,c in ((.5,2.2,1,navy),(1.15,1.6,.38,lemon),(4.7,.66,7,steel),(8.3,1.1,.6,amber),(8.75,2.6,.45,navy),(10,1.8,2.1,'ffe498'),(11.2,2.7,.5,teal),(11.65,2,.5,blue),(12.1,1.1,.6,lemon)):
            disc(g,x,y,z,d,h,c,'glow' if y==10 else 'plastic')
        for s in (-1,1):
            b(g,x+s*.92,10,z,.18,2.2,.3,navy)
    def blossom(b,g,x,y,z,s):
        # Paper lantern blossoms, spreading limbs and split pink crowns.
        def p(a,h,c,w,t,d,color,**kw):
            b(g,x+s*a,y+s*h,z+s*c,s*w,s*t,s*d,color,**kw)
        p(0,4,0,2,8,2,'723648',rz=-9)
        for side in (-1,1):
            p(side*2,7,0,1.45,7,1.6,'824036',rz=-side*48)
            p(side*4.7,9,0,1,5,1,'64364a',rz=-side*11)
            p(side,1.1,-.5,2,3,2,'6d3240',rz=side*37)
        for a,h,c,d in [(-5,10,0,6),(4,10,1,7),(0,11,-3,7),(-2,12,3,5),(0,14,0,7),(3,15,-1,4)]:
            p(a,h,c,d,3,d*.91,'cc427e',ry=a*6,rz=a)
            p(a,h+1,c,d*1.06,2.4,d,'fa78a0',ry=a*6,rz=a,material='studs')
            p(a,h+2.3,c,d*.76,1.45,d*.74,'ffb2b2',ry=a*6,rz=a,material='studs')
            p(a,h-.45,c-d*.42,1.4,.8,1.2,'ff8ab2',rz=15)
        for i in (-5,4):
            p(i,8,-1,.13,3,.13,bark)
            p(i,6.8,-1,.9,1.2,.9,amber)
            p(i,6.8,-1,1.04,.85,1.04,'ffdf6d',material='glow')
    def bank(g,x,z,w,h,d):
        b(g,x,h/2-1,z,w,h+2,d,'b46742',material='studs',solid=True)
        b(g,x,h-2,z,w+.35,2.3,d+.35,'d78c4d')
        b(g,x,h-.55,z,w+.6,.65,d+.6,'94523c')
        b(g,x,h+.4,z,w+.8,1.3,d+.8,'5cba3a',material='studs')
    def fence(g,x,z,n,ax):
        for k in range(n+1):
            a=x+8*k*ax
            c=z+8*k*(1-ax)
            b(g,a,1.6,c,1,3.2,1,bark)
            b(g,a,3.26,c,1.2,.28,1.2,'e29344',material='studs')
            if k==n: break
            c+=4*(1-ax)
            for y in (.61,2.56):
                b(g,a+4*ax,y,c,8 if ax else .43,.53,.43 if ax else 8,wood)
            b(g,a+4*ax,1.55,c,8.1 if ax else .36,.43,.36 if ax else 8,'9c512b',rz=14*ax,rx=-14*(1-ax))

    g='Market'
    lawn(g,0,30,400,60,'80d943','8cde4d',10)
    for s in (-1,1):
        bank(g,s*135,0,130,19,5)
        bank(g,s*198,30,5,21,60)
        for j in range(8):
            x=s*(78+16*j)
            h=random.randint(3,9)
            bank(g,x,-4,15,h+17,11)
            if j in (2,4): (blossom if j==2 else oak)(b,g,x,h+18,-4,1.15)
        for j in range(3):
            bank(g,s*191,12+j*20,10,4+j*3,19)
            (blossom if j==1 else oak)(b,g,s*190,5+j*3,12+j*20,1.05)
        hedge(g,s*145,16)
        blossom(b,g,s*147,0,20,1.24)
        lamp(g,s*170,25)
        for j in range(4):
            x=s*(48+22*j)
            b(g,x,.08,15,20,.18,20,'e3ded0',material='studs')
            b(g,x,.18,12,12,.32,8,navy,solid=True)
            b(g,x,.1,26,9,.15,5,'fff2d6',ry=5)
            hedge(g,x+9*s,26)
        # Observation towers flanking the run, each with a rotating-looking gear dial.
        x=s*81
        for y,h,d,c in [(21,3,15,navy),(26,8,12,white),(30,1,14,amber),(32,3,13,blue),(34,1.5,10,teal),(35,1,7,sky)]:
            disc(g,x,y,-1,d,h,c)
        for k in range(8):
            a=k*pi/4
            b(g,x+6*sin(a),26,-1+6*cos(a),2,5,.55,navy,ry=k*45)
            b(g,x+6.4*sin(a),26,-1+6.4*cos(a),1.2,4,.55,mint,ry=k*45)
        b(g,x,39,-1,.65,8,.65,navy)
        b(g,x+3*s,41,-1,6,3,.45,'ff4d5f')
        b(g,x+3*s,41,-1,1.7,1.7,.6,white,rz=45)
        # Warm limestone promenade and blue ceramic edging.
        for j in range(14):
            x=s*(18+12*j)
            b(g,x,.06,35,11.9,.12,11,'f6e3b6' if j%2 else 'ffedc9',material='studs')
            for dz in (-6,6):
                b(g,x,.09,35+dz,11.98,.18,1,'e1a356')
        for j in range(4):
            x=s*(29+43*j)
            lamp(g,x,44)
            hedge(g,x+6*s,44)
            hedge(g,x-6*s,44)
        for j in range(4):
            x=s*(13+j*9)
            b(g,x,.13,35,1.4,.13,1.4,teal,ry=45)
        for j in range(3):
            x=s*(47+j*31)
            for k in range(9):
                t=(k+.5)/9
                y=19-4*sin(t*3.14159)
                b(g,x+s*31*t,y,4,3.65,.14,.14,navy,rz=-s*22*cos(t*3.14159))
                b(g,x+s*31*t,y-.6,4,.85,1.05,.85,[lemon,'ff7368',mint][k%3],shape='ball',material='glow')
    # Leave the crossing level and clear for players and large pets.
    for x in (-6,6):
        b(g,x,.06,35,11.9,.12,11,'ffedc9',material='studs')
        for dz in (-6,6):
            b(g,x,.09,35+dz,11.98,.18,1,'e1a356')
    for side in (-1,1):
        hedge(g,side*23,24)
        hedge(g,side*32,24)
        lamp(g,side*32,21)
    for z in (14,19,51,56):
        for s in (-1,1):
            b(g,s*1.55,.10,z,4,.14,1.1,white,ry=-30*s)

    g='Paddocks'
    lawn(g,0,110,400,100,'7bcf40','86d948',10)
    for s in (-1,1):
        bank(g,s*198,110,5,21,100)
        for j in range(4):
            oak(b,g,s*191,0,70+j*24,1.1)
    for index,x in enumerate((0,-76,76,-152,152)):
        accent=[mint,'ffbc38','ff7590','ad91ff','59cdff'][index]
        fence(g,x-32,148,8,1)
        for s in (-1,1):
            fence(g,x+32*s,76,9,0)
            fence(g,x+(-32 if s<0 else 8),76,3,1)
            lamp(g,x+8*s,76)
            hedge(g,x+23*s,141)
            b(g,x+18*s,.09,83,22,.17,13,'e2f2e6',material='studs')
            b(g,x+18*s,.17,89,22,.2,.7,accent)
        for j in range(8):
            b(g,x+sin(j*2),.1,50+j*4,6,.2,3.6,'fff2d6',ry=(-1)**j*8,material='studs')
        # Pet lodge with a recessed sleeping bay, glowing windows and a paw medallion.
        b(g,x,.4,139,31,.8,13,navy)
        b(g,x,.91,138.8,30,.28,13,wood,material='studs')
        b(g,x,5,144,27,8,2,bark)
        b(g,x,4.9,142.8,11,7.7,.5,navy)
        b(g,x,1.45,137.8,9,.94,6,accent,shape='ball')
        b(g,x,1.3,132,11,.56,1.2,lemon)
        b(g,x,.5,131,12,.95,1.4,wood,material='studs')
        b(g,x,9,139,27,1,10,bark)
        for s in (-1,1):
            a=x+9.5*s
            b(g,a,5,139.5,8,8,10,wood,material='studs')
            b(g,a,5.3,134.4,5,4.3,.6,navy)
            b(g,a,5.3,134,4.3,3.6,.32,'ffbe50',material='glow')
            b(g,a,5.3,133.78,.32,3.9,.38,bark)
            b(g,a,5.3,133.75,4.5,.32,.42,bark)
            b(g,a,3,134,5.7,.6,1.6,white)
            for dx in (5.7,13.3):
                b(g,x+dx*s,5,134,1.1,8,1.2,bark)
                b(g,x+dx*s,1.8,134,1.5,1.55,1.6,accent)
            b(g,x+5*s,7.7,134,1.1,3,1.3,bark,rz=-s*45)
            for j in range(5):
                b(g,x+s*(1.55+3*j),14.1-j*1.1,139,3.5,.95,13,accent,rz=-20*s,material='studs')
                b(g,x+s*(1.55+3*j),11.2-j*.55,139,3.1,5.6-j*1.1,10,wood)
            b(g,x+s*7.65,11.7,132.4,16.5,1.1,.82,white,rz=-20*s)
        b(g,x,14.8,139,1.8,1,13.4,navy)
        for z,d,c in ((131.9,6.8,navy),(131.54,6.2,lemon),(131.2,5.55,navy)):
            b(g,x,12,z,.55,d,d,c,ry=90,shape='cylinder')
        b(g,x,11.24,130.8,3,2,.65,white,shape='ball')
        for dx in (-1.65,-.58,.58,1.65):
            b(g,x+dx,13.69-abs(dx)*.59,130.8,.92,1.28,.64,white,rz=-dx*15,shape='ball')
    g='Orchard'
    for j in range(-10,11):
        h=random.randrange(15,29)
        bank(g,j*20,157,20,h,6)
        bank(g,j*20,153,20,h*.35,7)
        (blossom if j%3==0 else oak)(b,g,j*20,h*.35+1,153,random.uniform(1,1.65))
        if j%2==0:
            (blossom if j%4==0 else oak)(b,g,j*20,h+1,157,1.35)
