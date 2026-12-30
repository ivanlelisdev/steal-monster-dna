"""Helix street. Coordinates are local to the shop, with the counter facing +Z."""
from math import sin, cos, pi, degrees, atan2

INK, STEEL, ICE, WHITE = '202044', '465389', 'adcaff', 'fff8dd'
BROWN, WOOD, OAK = '753433', 'c16b35', 'ffa952'
BRASS, GOLD, LEMON = 'de741b', 'ffbd18', 'ffef79'
RED, ROSE, PINK = 'b52248', 'ff4259', 'ff79bf'
TEAL, MINT, SKY = '146388', '43ffd0', '26caff'
PLUM, LILAC = '692dac', 'b974ff'
RAINBOW = [ROSE, OAK, LEMON, MINT, SKY, LILAC, PINK]


def build(box):
    def b(x, y, z, w, h, d, color, rx=0, ry=0, rz=0, shape='box', material='plastic'):
        assert min(w, h, d) > 0 and len(color) == 6
        box(name, center+x, y, 12+z, w, h, d, color, rx, ry, rz, shape, material)

    def disc(x, y, z, diameter, depth, color, material='plastic'):
        b(x, y, z, depth, diameter, diameter, color, ry=90, shape='cylinder', material=material)

    def drum(x, y, z, diameter, height, color, material='plastic'):
        b(x, y, z, height, diameter, diameter, color, rz=90, shape='cylinder', material=material)

    def gem(x, y, z, size, color):
        b(x, y, z, size, size, size, color, 35, 0, 45)

    def star(x, y, z, size, color):
        b(x, y, z, size*.23, size, .25, color)
        b(x, y, z, size*.85, size*.23, .25, color)
        b(x, y, z, size*.45, size*.45, .29, color, rz=45)

    def coin(x, y, z, d):
        for offset, ratio, color in [(0, 1, BRASS), (.24, .97, LEMON), (.36, .82, GOLD)]:
            disc(x, y, z+offset, d*ratio, .38, color)
        b(x, y, z+.56, .29*d, .29*d, .22, BRASS, rz=45)
        b(x, y+.07, z+.66, .23*d, .23*d, .17, LEMON, rz=45)

    def present(x, y, z, size, color, ribbon):
        q = size
        b(x, y+q*.44, z, q, q*.88, q, color, material='studs')
        b(x, y+q*.91, z, 1.09*q, q*.22, q*1.09, color, material='studs')
        b(x, y+q*.52, z, q*.22, 1.04*q, 1.11*q, ribbon)
        b(x, y+q*.52, z, q*1.11, 1.04*q, q*.22, ribbon)
        for s in (-1, 1):
            b(x+s*q*.18, y+q*1.14, z, q*.4, q*.18, q*.21, ribbon, rz=25*s)
        gem(x, y+q*1.12, z+.08*q, q*.16, ribbon)

    shops = [('Sell', -48, ROSE), ('Fusion', -70, SKY), ('Hybrid', -92, LILAC),
             ('Index', -114, MINT), ('Trails', 48, GOLD),
             ('Events', 92, ROSE), ('Leaders', 70, GOLD)]
    for name, center, accent in shops:
        if name in ("Index", "Events"):
            # Stepped enamel plinth and inset interaction target.
            for w, h, y, c in [(19, .48, .24, INK), (18.5, .19, .55, accent), (18, .36, .8, STEEL)]:
                b(0, y, -.75, w, h, 13, c, material='studs' if c == STEEL else 'plastic')
            for s in (-1, 1):
                for i in range(3):
                    b(s*(5.5+i), .58, 5.82, .52, .48, .18, WHITE, rz=-24)
            for diam, y, c in [(6, .22, INK), (5.6, .5, accent), (4.9, .69, WHITE)]:
                drum(0, y, 5.4, diam, .33, c)
            for s in (-1, 1):
                b(s*.67, .91, 5.3, 1.9, .12, .62, accent, ry=-s*32)

        else:
            navy, blue, cyan = '0b2049', '085cec', '19edff'
            silver, graphite = 'c1c9da', '343349'
            if name != 'Leaders':
                b(0,.61,0,19,1.22,10,navy)
            for w,y,d,c in [(5,.28,3,STEEL),(4.8,.52,2.9,ICE),(4,.6,2.3,WHITE),(3.65,.68,2,cyan)]:
                b(0,y,6,w,.3,d,c,material='glow' if c==cyan else 'plastic')

        if name in ('Trails','Sell'):
            run = name == 'Trails'
            trim = blue if run else RED
            # Two attendants, with the same smile and different uniforms.
            b(0,4.86,0,3.55,4,2,WHITE)
            b(0,5.08,1,3.48,2.4,.28,blue if run else navy)
            for s in (-1,1):
                b(s*1.23,6.12,1.12,.4,1.62,.23,trim if run else navy)
                disc(s*1.23,5.88,1.29,.27,.15,STEEL)
                b(s*2.33,5.96,.15,1.29,1.78,1.69,WHITE,rz=s*26)
                b(s*2.91,4.92,.47,1.25,1.64,1.45,'ffce05',rx=-20,rz=s*23)
            drum(0,7.96,.14,2.93,2.35,'ffcc00')
            for s in (-1,1):
                disc(.42*s,8.12,1.58,.245,.15,INK)
            for i in range(-3,4):
                b(i*.155,7.43+.034*i*i,1.59-.009*i*i,.21,.13,.13,INK,rz=i*22)
            drum(0,9.29,.14,3.04,.76,blue if run else graphite)
            drum(0,9.68,.14,2.58,.28,blue if run else graphite)
            drum(0,9.02,.46,3.46,.22,trim)
            if run:
                b(0,9.43,1.62,1.43,.74,.2,WHITE)
                b(0,9.43,1.76,.42,.42,.12,SKY,rz=45)
                b(0,2.98,3,16,3.62,1.6,navy)
                b(0,4.79,2,15.1,.74,4,WHITE)
                for s in (-1,1):
                    for z in (-3,2.9):
                        b(s*7.24,6.05,z,1.79,10.4,1.8,navy,rz=s*11)
                        b(s*7.24,6.05,z+.94,.72,9,.19,blue,rz=s*11)
                        b(s*8.07,1.55,z,2.33,.83,2.2,silver)
                        b(s*6.43,10.02,z,2.45,.88,2.3,silver)
                    for j in (0,.78):
                        for direction in (-1,1):
                            b(s*5.21+j,2.96+.24*direction,3.89,.76,.29,.22,WHITE,rz=-42*direction)
                b(0,10.96,0,18.3,1.2,10,navy)
                b(0,11,5.06,15,.24,.16,cyan,material='glow')
                b(0,12.36,0,18.35,.8,10.4,blue,rx=14)
                for x in (2.1,4.36):
                    b(x+1.1,12.82,0,1.48,.08,10.23,WHITE,rx=14.42,ry=13.57,rz=3.38)
                # Winged sneaker, sloped toe, layered sole and flight feathers.
                b(1,12.93,1,7.8,.75,3.4,navy)
                b(1,13.51,1,8.2,.77,3.6,navy)
                b(1,14,1,8.42,.78,3.7,WHITE)
                b(1,14.89,1,8.14,1.4,3.46,'00cefa')
                b(-1.63,15.64,1,3.15,2,3.48,'00cefa')
                disc(4.82,14.7,1,1.82,3.38,SKY)
                b(1.42,15.69,1,5.3,1,3.42,'00cefa',rz=-16)
                for z in (-.78,2.78):
                    for i in range(3):
                        b(1+i*.76,15.14,z,.36,1.27,.12,WHITE,rz=-29)
                    for i in range(3):
                        b(-4.29-i*.37,14.69+i*.87,z,3.16+i*.65,.83,.56,WHITE,rz=-12)
                        disc(-2.78,14.77+i*.86,z,.89,.58,WHITE)
                for i in range(4):
                    b(.3+i*.74,16.53-i*.21,1,.29,.25,3.57,WHITE,rz=-16)
            else:
                for s in (-1,1):
                    for z in (-3.2,3.25):
                        b(s*7.38,6.85,z,1.28,11.53,1.3,WOOD)
                for i in range(4):
                    b(0,1.64+i*.86,3,13.6,.814,1.37,WOOD if i%2 else 'dd8435')
                b(0,4.76,2.25,17,.65,4.1,SKY)
                for i in range(-4,5):
                    c=WHITE if i%2 else ROSE
                    b(i*2,13.74,0,2,1,10.7,c,rx=16)
                    b(i*2,11.86,5,2,1.44,.89,c)
                b(5,5.93,2.56,3.25,1.68,2.14,STEEL)
                b(5,6.93,2.5,2.32,1.38,.87,silver)
                b(5,6.98,2.98,1.95,.9,.17,INK)
        elif name == 'Fusion':
            for s in (-1,1):
                b(5*s,2.58,0,3.2,3.8,3,navy,rz=-s*23)
            for i in range(36):
                a=i*pi/18
                b(6.75*sin(a),9+6.75*cos(a),0,1.62,2.24,3.15,'134462',rz=-10*i)
                if i%6==0:
                    disc(6.75*sin(a),9+6.75*cos(a),1.62,1.2,.26,INK)
                    disc(6.75*sin(a),9+6.75*cos(a),1.83,.95,.32,silver)
            for i in range(3):
                a=2*pi*i/3
                for dist,d,h,c in [(5.36,2.25,.67,silver),(4,1.67,2.64,cyan),(2.98,2.25,.52,silver),(2,.23,1.55,cyan)]:
                    b(dist*sin(a),9+dist*cos(a),0,h,d,d,c,rz=90-i*120,shape='cylinder',material='glow' if c==cyan else 'plastic')
            b(0,9,0,3.32,3.32,3.32,cyan,shape='ball',material='glow')
        elif name == 'Hybrid':
            b(0,4.65,0,15,6.9,6,graphite)
            b(0,8,0,12.4,1.13,5.65,STEEL)
            for s in (-1,1):
                b(6.83*s,3.58,2.4,2.54,4.65,2.23,'733865')
                disc(s*6.83,2.35,3.58,.76,.3,silver)
                for dist,d,h,c in [(1,2.3,3,graphite),(2.35,3.73,.74,silver),(4.3,3.24,3.42,'8f4eb5' if s<0 else '17bdaa'),(6.11,3.77,.71,silver),(6.94,2.71,1,graphite)]:
                    b(s*(1.1+dist*.5),8+dist*.866,0,h,d,d,c,rz=90-s*30,shape='cylinder')
            for z,d,c in [(3,8.35,INK),(3.33,8,silver),(3.61,5.75,graphite),(3.8,5.24,'502562')]:
                disc(0,5.25,z,d,.39,c)
            for x in (-2.4,2.4):
                for y in (2.87,7.63):
                    disc(x,y,3.72,.77,.36,STEEL)
            b(3.41,5.25,4.15,2.72,1.13,.74,silver)
            drum(4.63,5.25,4.15,.91,2.75,STEEL)
            disc(-5,9.5,2.11,2.74,1,INK)
            disc(-5,9.5,2.67,2.31,.21,WHITE)
            b(-4.72,9.76,2.85,1.15,.14,.16,RED,rz=42)
            disc(-5,9.5,2.91,.37,.16,INK)
        elif name == 'Leaders':
            for s in (-1,1):
                b(s*7.94,2.7,0,1.85,5.4,2,navy)
                b(s*7.94,.74,0,3.24,1.48,3.23,navy)
            b(0,10,0,19.8,10.8,1.6,navy)
            b(0,10,.78,19.5,10.45,.52,GOLD)
            b(0,10,1,18.56,9.55,.43,navy)
        elif name == 'Index':
            # Open atlas on a two-storey bookcase.
            b(0, 5.38, -2.2, 15, 9, 2, BROWN, material='studs')
            for x in (-7, 0, 7):
                b(x, 5, .6, .85, 8, 5, WOOD)
            for y in (1.4, 5.4, 9.4):
                b(0, y, .5, 16.3, .69, 6, OAK)
                b(0, y, 3.6, 16.5, .28, .31, GOLD)
            for i in range(2):
                for j in range(10):
                    x = (j%5-2)*1.16+(-3.54 if j<5 else 3.54)
                    h = 2.34+(i*3+j*2)%5*.2
                    b(x, 1.76+i*4+h/2, 1.4, 1.06, h, 3.52, RAINBOW[(j+i*3)%7])
                    b(x, 2.39+i*4, 3.2, 1.06, .23, .13, LEMON)
            for s in (-1,1):
                b(s*3.48, 13.52, 0, 7.2, 7.3, 1, TEAL, rz=s*12)
                b(s*3.25, 13.62, .79, 6.4, 6.3, .7, WHITE, rz=s*12)
                for i in range(4):
                    b(s*3.38, 11.8+i*1.12, 1.19, 4.3, .4, .17, ICE, rz=s*12)
            b(0, 13.3, 1.6, .53, 7.3, .52, MINT)
            gem(0, 13.6, 2, 2.6, GOLD)
            star(0, 13.6, 4, 1.94, WHITE)

        elif name == 'Events':
            # Circus marquee and an oversized clock with brass winding keys.
            for i in range(-4, 5):
                col = WHITE if i%2 else ROSE
                x = 1.72*i
                b(x, 5, -2.3, 1.72, 8, 6, col, material='studs')
                b(x, 10.6-.48*abs(i), -.6, 1.74, 1.18, 10, col, rx=15)
                disc(x, 9-.48*abs(i), 4.16, 1.71, .74, col)
            for s in (-1,1):
                b(7*s, 5.58, 3, .73, 9.14, .73, GOLD)
                gem(7*s, 11, 3, 1.65, GOLD)
                for j in range(5):
                    disc(7*s, 2.13+1.47*j, 3.43, .73, .3, LEMON, 'glow')
                b(3.95*s, 16.9, 1.3, 4.42, 1.56, 2.66, GOLD, rz=-s*29)
                star(6.6*s, 14.2, 1.3, 2.6, LEMON)
            for d,z,c in [(11, 2, INK), (10.3, 3, GOLD), (9.65, 3.56, RED), (8.7, 4.15, WHITE)]:
                disc(0, 12, z, d, 1.12, c)
            for i in range(12):
                a=i*pi/6
                b(3.6*sin(a), 12+3.6*cos(a), 4.8, .34, .81, .22, INK, rz=-30*i)
            b(-.85, 12.65, 5, .6, 2.42, .31, INK, rz=53)
            b(.75, 13.26, 5, .45, 3.32, .31, RED, rz=-31)
            disc(0, 12, 5.27, 1.28, .39, GOLD)
            for s in (-1,1):
                b(s*3, 2.7, 2.5, 6, 3.4, 4, RED, material='studs')
                for j in range(3):
                    star(s*(1+j*2), 2.67, 4.55, 1.5, LEMON)
