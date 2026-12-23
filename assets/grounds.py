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
    lawn(g,0,30,300,60,'80d943','8cde4d',10)
    for s in (-1,1):
        bank(g,s*110,0,80,19,5)
        bank(g,s*148,30,5,21,60)
        for j in range(5):
            x=s*(78+16*j)
            h=random.randint(3,9)
            bank(g,x,-4,15,h+17,11)
            if j in (2,4): (blossom if j==2 else oak)(b,g,x,h+18,-4,1.15)
        for j in range(3):
            bank(g,s*141,12+j*20,10,4+j*3,19)
            (blossom if j==1 else oak)(b,g,s*140,5+j*3,12+j*20,1.05)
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
        for j in range(9):
            x=s*(18+12*j)
            b(g,x,.06,35,11.9,.12,11,'f6e3b6' if j%2 else 'ffedc9',material='studs')
            for dz in (-6,6):
                b(g,x,.09,35+dz,11.98,.18,1,'e1a356')
        for j in range(3):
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
    for y,d,c in ((.16,32,'c88740'),(.24,30,'fff3cf'),(.32,25,navy),(.395,23,teal),(.47,20,navy)):
        disc(g,0,y,35,d,.14,c)
    for j in range(16):
        a=radians(j*22.5)
        b(g,11*cos(a),.54,35+11*sin(a),.65,.12,1.8,lemon if j%4==0 else white,ry=-j*22.5)
    for j in range(-6,7):
        x=3.7*cos(j*.48)
        b(g,0,.595,35+j,max(.2,2*abs(x)),.11,.42,white)
        for s in (-1,1):
            disc(g,x*s,.7,35+j,1.42,.16,mint if s>0 else lemon)
    for z in (14,19,51,56):
        for s in (-1,1):
            b(g,s*1.55,.10,z,4,.14,1.1,white,ry=-30*s)

    g='Paddocks'
    lawn(g,0,100,300,80,'7bcf40','86d948',10)
    for s in (-1,1):
        bank(g,s*148,100,5,21,80)
        for j in range(3):
            oak(b,g,s*141,0,70+j*24,1.25)
    for index,x in enumerate((0,-56,56,-112,112)):
        accent=[mint,'ffbc38','ff7590','ad91ff','59cdff'][index]
        fence(g,x-24,112,6,1)
        for s in (-1,1):
            fence(g,x+24*s,64,6,0)
            fence(g,x+(-24 if s<0 else 8),64,2,1)
            lamp(g,x+8*s,64)
            hedge(g,x+18*s,108)
            b(g,x+16*s,.09,71,15,.17,13,'e2f2e6',material='studs')
            b(g,x+16*s,.17,77,15,.2,.7,accent)
        for j in range(5):
            b(g,x+sin(j*2),.1,50+j*4,6,.2,3.6,'fff2d6',ry=(-1)**j*8,material='studs')
        # Glass seed lab with an illuminated double helix.
        for y,w,h,d,c in ((.6,27,1.2,7,navy),(1.4,26,.45,7.2,accent),(5.3,18,8,4,steel),(9,22,1,6,white),(10,20,1.2,6.5,blue),(10.8,18,.5,6,accent)):
            b(g,x,y,108,w,h,d,c)
        b(g,x,5.2,105.85,12,6.8,.4,navy)
        for j in range(-5,6):
            offset=3.6*cos(j*.62)
            b(g,x,5+j*.54,105.5,max(.2,abs(offset)*2),.17,.22,white)
            for s in (-1,1):
                b(g,x+offset*s,5+j*.54,105.2,.88,.88,.88,accent if s==1 else lemon,shape='ball')
        for s in (-1,1):
            for y,d,h,c,m in ((1.8,5,1,steel,'plastic'),(2.4,5.3,.3,lemon,'plastic'),(6,4.7,7,sky,'glass'),(6,1.7,7,accent,'glow'),(9.5,5.4,.7,navy,'plastic'),(10,5,.5,white,'plastic'),(10.7,4.2,1,blue,'plastic'),(11.5,2.8,.65,accent,'plastic')):
                disc(g,x+10*s,y,108,d,h,c,m)
            for y in (3.2,8.6):
                disc(g,x+s*10,y,108,4.9,.32,teal)
            b(g,x+7*s,5,105,1.6,7,1.4,white)
            for j in range(3):
                b(g,x+7*s,4+j,104.2,1,.55,.2,blue,rz=-15)
        for dz in (0,3):
            b(g,x,9.5,108+dz,3.9,3.9,.6,amber,rz=45)
        for a in (0,90):
            b(g,x,10,104,1,3,.42,white,rz=a)
    g='Orchard'
    for j in range(-7,8):
        h=random.randrange(15,29)
        bank(g,j*20,137,20,h,6)
        bank(g,j*20,128,20,h*.35,12)
        (blossom if j%3==0 else oak)(b,g,j*20,h*.35+1,127,random.uniform(1,1.65))
        if j%2==0:
            (blossom if j%4==0 else oak)(b,g,j*20,h+1,137,1.35)
