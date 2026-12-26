"""Detail pass for treadmills.py --detail 1/2/3."""
# Avoid a scene-wide operator update for each piece of trim.
def primitive(name,p,m,e,op,**kw):
    bm=bmesh.new()
    op(bm,**kw)
    data=b.data.meshes.new(name)
    bm.to_mesh(data)
    bm.free()
    return finish(b.data.objects.new(name,data),name,p,m,e)

def box(name,pos,size,m,edge=.07,rot=0):
    from mathutils import Matrix
    o=primitive(name,pos,m,edge,bmesh.ops.create_cube,size=1,matrix=Matrix.Diagonal((*size,1)))
    o.rotation_euler.y=rot
    return o

def orb(name,pos,size,m):
    o=primitive(name,pos,m,0,bmesh.ops.create_uvsphere,u_segments=24,v_segments=14,radius=1)
    o.scale=size
    return o

def rod(name,a,z,r,m,edge=.035,n=32):
    v=Vector(z)-Vector(a)
    o=primitive(name,Vector(a)+v/2,m,edge,bmesh.ops.create_cone,cap_ends=True,
                segments=n,radius1=r,radius2=r,depth=v.length)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    return o

def ring(name,pos,r,t,m):
    count=40
    vs=[((r+t*cos(j*pi/5))*cos(k*2*pi/count),(r+t*cos(j*pi/5))*sin(k*2*pi/count),t*sin(j*pi/5))
        for k in range(count) for j in range(10)]
    faces=[(k+j,k+(j+1)%10,(k+10+(j+1)%10)%len(vs),(k+10+j)%len(vs))
           for k in range(0,len(vs),10) for j in range(10)]
    o=mesh(name,vs,faces,m)
    o.location=pos
    return o

def detail(i):
    a,d,g=palette[i-1]
    trim=silver if i in (1,2,3,4,6,8,13,14,21) else gold if i>=9 else d
    for j in range(23):
        block((0,-5+j*.43,1.16),(5.21,.048,.016),steel,.006)
    for s in (-1,1):
        x=s*3.46
        u=s*4.4
        block((s*2.57,0,1.19),(.09,10,.07),g,.03)
        for j in range(8):
            block((s*2.28,-4.56+j*1.23,1.19),(.21,.47,.05),d,.02).rotation_euler.z=s*.38
        if i not in (10,13,15):
            block((x,-5.39,.96),(1.37,.45,1.18),black,.19)
            block((x,-5.6,1.12),(1.11,.14,.43),trim,.065)
            for k in (-1,0,1):
                block((x+k*.33,-5.69,1.12),(.24,.09,.27),g,.04)
        for j in range(4):
            block((x,-4.77+j*.54,1.7),(.85,.32,.12),rubber,.04).rotation_euler.z=s*.32
        for y in (-2,3):
            bar((x,y,1.51),(x,y,1.99),.49,black)
            bar((x,y,1.89),(x,y,2.09),.45,trim)
        for j in range(5):
            bar((x,-1.06+j*.42,3.87),(x,-.97+j*.42,3.87),.34,steel)
        tube([(x,-1.87,3.2),(x,-1.63,3.75),(x,-1.33,3.87)],.31,trim)
        for j in range(3):
            block((s*2.68,2.58,4.68+j*.43),(.27,.28,.26),trim,.065)
        bar((s*2.05,-5.12,.79),(s*2.54,-5.12,.79),.42,black)
        bar((s*1.94,-5.12,.79),(s*2.09,-5.12,.79),.4,g)
        if i==1:
            block((u-s*.2,0,1),(.35,5,1.12),blue,.17)
            for j in range(3):
                block((u,-1.35+j*.9,1),(.13,.47,.87),white,.05).rotation_euler.x=-.52
        if i==2:
            tube([(x,-4.95,1),(u,-4.5,2),(u,-3.4,2.37),(u,-2,1.4)],.22,lime)
            bar((x,3,4.8),(x,3,6.85),.18,steel)
            for j in range(2):ball((x,2.85,5.85+j*.74),.34,hot)
        if i==3:
            for j in range(3):
                bar((u,-3+j*1.6,1.86),(u,-2.72+j*1.6,1.86),.5,blue)
            block((x,4.7,4.2),(.29,.55,3.9),black)
            block((x,4.7,6),(.39,2.25,1.17),cyan)
        if i==4:
            for j in range(4):
                bar((u,-2+j*.94,1.59),(u,-1.81+j*.94,1.59),1.17,black)
            for j in range(3):
                tube([(u,2,1.6+j*.41),(u,4,1.7+j*.56),(u,5.8+j*.5,2+j*.6,.01)],.41,hot if j==1 else amber)
        if i==5:
            for y in (-3,2.6):
                hoop((u,y,1.54),.71,.11,black)
                ball((u,y,1.6),(.58,.58,.17),lilac)
            for j in range(5):
                t=j*pi/4
                ball((2.7*s*cos(t),3.78,5.1+2.7*sin(t)),.24,pink)
        if i==6:
            prism('Thunder',[(x-.1,7.15),(x-.89,5.67),(x-.15,5.67),(x-.4,4.55),(x+.85,6.07),(x+.2,6.07),(x+.63,7.15)],3,3.23,hot,.045)
            for j in range(3):hoop((x,4,8),.84+j*.23,.054,cyan)
        if i==7:
            for z in (4.2,7.3):hoop((x,4,z),.82,.12,steel)
            for j in range(4):
                bar((u,1+j*.55,1),(u,1+j*.55,2+j*.53),.28,black)
                ball((u,1+j*.55,2+j*.53),.28,lime)
            for j in range(3):ball((x+s*.65*sin(j),4,8.3+j*.48),.24-j*.045,mint)
        if i==8:
            for j in range(3):block((x,3.83,5.54+j*.47),(2.94,.07,.07),silver,.02).rotation_euler.y=s*.3
            for j in range(3):
                tube([(x,-4.45+j*3.5,1),(u,-3.48+j*3.5,2.22),(x,-2.5+j*3.5,1)],.21,white)
        if i==9:
            for j in range(3):
                y=-3+j*2.5
                tube([(u,y,2.35),(s*5,y,2),(s*5,y,1.14+j*.28,.36)],.29,hot)
                ball((s*5,y,1.14+j*.28),.22,hot)
            for j in range(2):
                tube([(x,3,4),(s*(5-j),3.45,4.65+j),(s*(7-j),4,5+j*2,.04)],.098,gold)
        if i==10:
            for j in range(8):
                y=j-4
                blade((x,y,1.7),(x+s*.72,y+.61,2.46),.34,chart)
                blade((x,3.37,7.32),(x+s*(j-4)*.74,2.79,7.1+sin(j)*1.23),.43,leaf)
            for j in range(5):ball((s*(1+j),2.84,7+.49*sin(j)),.25,red)
        if i==11:
            for j in range(5):
                ball((x,3.48,2.4+j*.89),.25,hot)
                bar((x,4,2+j*.88),(x,4,2.41+j*.88),.34,red)
            for j in range(3):
                y=-3+j*3
                for k in range(5):
                    t=k*pi*.4
                    ball((u,y+.42*cos(t),2+.42*sin(t)),.32,red)
                ball((u+s*.27,y,2),.4,gold)
        if i==12:
            for j in range(3):
                y=j*2.8-3
                hoop((s*4.7,y,1.85),.57,.09,gold,2)
                ball((u,y,1),.42,black)
            tube([(x,-5,1.92),(x,-2,3.08),(x,1,2.11),(x,4,3.19)],.13,bone)
            for j in range(4):bar((x,-4+j*2,1.49),(x,-4+j*2,2.72),.16,gold)
        if i==13:
            ball((x,-3.5,1.86),(1.12,2.21,.85),blue)
            ball((x,-4.31,1.33),(1.13,1.65,.53),white)
            ball((x,-4.67,1.62),(1.15,1.37,.26),navy)
            for k in range(5):
                tube([(x+(k-2)*.4,-5.85+abs(2-k)*.12,1.93),(x+(k-2)*.4,-5.9+abs(2-k)*.12,1.44,.01)],.15,white)
            ball((u,-4.58,2.16),.26,navy)
            ball((u+s*.12,-4.72,2.23),.106,ice)
            for j in range(3):blade((u,j*.5-3,2),(u,j*.5-2.61,1.1),.12,navy)
        if i==14:
            for j in range(4):
                y=j*2.4-4
                ball((u,y,1.31),(.89,1.12,.44),white)
                for k in range(3):tube([(s*5,y+k*.46-.45,1.34),(s*5,y+k*.46-.45,.21+k*.21,.01)],.21,cyan)
            for j in range(3):glint(x+s*.64,2+j*.8,6+j*.91,.43)
        if i==15:
            for j in range(3):
                tube([(x,-4+j*.89,2.5),(u,-3+j*.89,3.6,.03)],.39,gold)
                ball((u,1+j*1.1,4+j*.57),.17,amber)
            for k in (-1,1):
                tube([(x+k*.42,-5.42,2.37),(x+k*.57,-5.63,1.39,.01)],.21,bone)
        if i==16:
            for j in range(6):
                y=j*.92-3.27
                ball((u,y,2.4+j*.15),(.57,.28,.14),gold)
            for j in range(3):
                blade((x,3,7),(x+s*(j-1)*1.22,3,8.59-abs(j-1)*.56),.38,gold)
            ball((x,1.42,7.66),.29,red)
        if i==17:
            ball((s*1.12,1.67,7.29),.21,amber)
            for j in range(3):
                tube([(s*(.45+j*.51),3.2,7.89),(s*(.89+j*.81),3.66,9.26-j*.42,.03)],.39,bone)
            for j in range(4):ball((u,j*1.95-3.8,1.29),.37,wood)
        if i==18:
            tube([(x,4,2),(x,4,7.21)],.12,gold)
            for j in range(4):
                y=-3+j*1.9
                ball((s*4.74,y,2.26),.19,gold)
                for k in (-1,1):
                    blade((s*4.74,y-k*.61,1.31),(s*4.74,y+k*.61,2.2),.115,red)
            blade((0,3,6.61),(s*4,4.2,8.13),.27,silver)
            bar((s*2.81,3.85,7.77),(s*4.12,4.2,8.27),.23,red)
        if i==19:
            for j in range(4):hoop((u,4,5.44+j*.37),.69,.042,red)
            tube([(x,4,7.51),(s*1.71,3.95,6.85),(0,4,7.13)],.08,gold)
            for j in range(4):
                xx=s*(1.52+j*.93)
                for k in range(5):ball((xx+.27*sin(k*1.257),3.68,8.41+.27*cos(k*1.257)+j*.12),.23,rose)
                ball((xx,3.53,8.4+j*.12),.16,hot)
        if i==20:
            for j in range(4):
                y=-3+j*1.82
                for k in range(3):
                    ball((s*(4.47+.32*k),y+.59*k,2.73+.62*k+sin(j)),.23-k*.047,mint)
            tube([(x,4,3),(u,4,6),(x,4,7.5),(s*2.44,4,7.11,.05)],.45,plum)
        if i==21:
            for j in range(4):
                t=j*pi*.5
                bar((s*5+.59*cos(t),4+.59*sin(t),4),(s*5+.59*cos(t),4+.59*sin(t),6),.078,black)
            for j in range(3):
                tube([(s*(.5+j*.46),3,7.63),(s*(1.3+j*.52),3,8.25),(s*(.9+j*.65),3,9.31-j*.42,.01)],.39,vine if j%2 else mint)
                tube([(x,j*2-4,1),(u,j*2-3,2.6),(u,j*2-1,3.46,.01)],.36,teal)
        if i==22:
            for j in range(6):
                blade((x,-3+j,1.4),(s*(5+j*.31),j+.45,2.38+j*.85),.16,gold)
                glint(s*(4.51+j*.36),j*.72,3.4+j*.94,.34)
            for j in range(3):blade((s*2.25,3,5.58),(s*(4.82-j*.65),3,6.61+j*.78),.57,white)
        if i==23:
            for k in (-1,1):
                bar((x+k*.83,4,4.2),(x+k*.83,4,7.41),.113,gold)
            for j in range(0 if s==1 else 1,7 if s==1 else 6):
                t=j*pi/6
                block((s*2.15*sin(t),3.35,7.3+2.15*cos(t)),(.34,.57,.5),gold,.053).rotation_euler.y=s*t
            hoop((x,4,5.84),.31,.09,gold)
        if i==24:
            for j in range(6):
                y=j*1.63-4.97
                t=j*.51
                tube([(s*4.89,y,1.6+t),(s*5.18,y+.64,2.78+t),(s*4.91,y+1.67,2.1+t)],.066,indigo)
                glint(s*5.35,y,3.02+t,.27)
                shell('Orbit shard',[(s*5.6,y,2+t,.01,.01),(s*5.6,y,2.41+t,.21,.21),(s*5.6,y,3+t,.01,.01)],gold,n=5,smooth=False)
    if i==3:block((0,4.8,6.17),(7.3,1.5,.28),blue)
    if i==19:
        block((0,3.49,7.53),(1.51,.33,1.46),gold)
        block((0,3.26,7.53),(1.27,.24,1.25),red)
        glint(0,3.08,7.53,.58)
    if i==22:
        hoop((0,3,7.76),1.32,.077,gold)
        glint(0,2.29,6.04,.93)
    if i==24:
        hoop((0,4,7.1),3.48,.06,gold).rotation_euler.y=.49
        ball((0,2.32,7.1),(.84,.24,.52),space)
        ball((0,2.06,7.1),(.16,.09,.45),hot)
    if i==9:
        ball((0,3,6.72),(1.15,.71,1),gold)
        for s in (-1,1):ball((s*.45,2.37,6.87),.19,black)
    if i==11:
        for j in range(9):ball((j-4,3.89,9.18),.17,hot)
    if i==14:
        for k in range(6):
            t=k*pi/3
            bar((0,3,7.28),(1.41*cos(t),3,7.28+1.41*sin(t)),.14,cyan)
            ball((1.41*cos(t),3,7.28+1.41*sin(t)),.18,ice)
        ball((0,3,7.28),.49,ice)
    if i==5:
        tube([(-2.45,2.74,6.23),(-1,2.74,6.35),(-.4,2.74,7.29),(.21,2.74,6.14),(.7,2.74,6.7),(1.7,2.74,6.23)],.095,pink)
