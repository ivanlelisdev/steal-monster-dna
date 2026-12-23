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
             ('Index', -114, MINT), ('Trails', 48, GOLD), ('Daily', 70, PINK),
             ('Events', 92, ROSE), ('Leaders', 114, GOLD)]
    for name, center, accent in shops:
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

        if name in ('Sell', 'Trails'):
            # Timber arcade with a double-pitch canvas canopy and scalloped valance.
            for s in (-1, 1):
                for z in (-5, 2):
                    b(6*s, 5.5, z, 1, 9, 1, BROWN)
                    b(6*s, 2, z, 1.5, 2, 1.5, WOOD)
                    b(6*s, 3, z, 1.65, .42, 1.65, LEMON)
                    b(4.9*s, 7.7, z, .75, 3.5, .75, WOOD, rz=-s*45)
                b(0, 9, s*3.6-1, 15, 1, 1, WOOD)
            b(0, 2.55, 2, 13, 3, 2.3, BROWN)
            for i in range(-5, 6):
                b(i*1.1, 2.45, 3.2, 1, 2.64, .32, OAK if i%2 else WOOD)
            b(0, 3.92, 2, 14, .55, 3, OAK, material='studs')
            b(0, 1.24, 3.42, 13, .48, .34, BROWN)
            for i in range(-4, 5):
                col = WHITE if i%2 else accent
                if name == 'Trails':
                    col = RAINBOW[(i+4)*7//9]
                x = i*1.86
                for s in (-1, 1):
                    b(x, 10.65, -1+s*2.63, 1.864, .65, 6.35, col, rx=s*30, material='studs')
                b(x, 8.74, 4.4, 1.86, .94, .57, col)
                disc(x, 8.32, 4.4, 1.85, .6, col)
            b(0, 12.29, -1, 17.45, .68, 1, BROWN)
            if name == 'Sell':
                coin(0, 14.15, 1, 7.5)
                for s in (-1, 1):
                    star(s*4.4, 14+s, 1, 2.2, LEMON)
                    for i in range(5):
                        drum(s*4.7, 4.34+i*.36, 2, 2, .34, LEMON if i%2 else GOLD)
                coin(0, 2.54, 3.6, 2.64)
                b(0, 4.7, 2, 4, 1, 2, TEAL)
                b(0, 5.64, 1.63, 3.3, 1.45, 1.2, STEEL, rx=-15)
                b(0, 5.64, 2.3, 2.65, .94, .15, MINT, rx=-15)
            else:
                # Winged high-top sneaker and speed streaks.
                b(1, 13.7, 1, 9, 1.3, 3.5, WHITE)
                b(1, 13, 1, 9.2, .55, 3.6, INK)
                b(-1.5, 15.5, 1, 4, 3.4, 3.35, SKY)
                b(2.15, 14.9, 1, 6.2, 1.7, 3.35, SKY, rz=-9)
                b(-1.6, 17.3, 1, 4.3, .77, 3.6, LEMON)
                for i in range(3):
                    b(-5-i*.48, 14.6+i*1.26, 1, 3.4+i, .77, 1.8, WHITE, rz=-12)
                    b(.7+i, 15.64-i*.21, 2.76, .43, 1, .4, WHITE, rz=-27)
                for i, col in enumerate(RAINBOW):
                    b((i-3)*1.49, 5.3, 2, 1, 2.1, 1, col, material='glass')
                    b((i-3)*1.49, 6.43, 2, .89, .42, .89, GOLD)

        elif name in ('Fusion', 'Hybrid'):
            # Pressure vessel with paired coolant stacks.
            for s in (-1, 1):
                x = s*6.35
                for y, diam, height, col in [(2, 4.6, 2, INK), (6, 3.35, 6, accent),
                                             (9.5, 4, 1, STEEL), (11, 2.7, 2, INK)]:
                    drum(x, y, -.8, diam, height, col)
                for y in (3, 4, 8, 9, 12):
                    drum(x, y, -.8, 3.95, .45, WHITE if y == 12 else STEEL)
                b(x, 6, .89, .52, 3.72, .3, WHITE, material='glow')
                b(x, 13, -1, 2.4, 2.1, 2.45, STEEL, rz=s*38)
                b(x*.72, 13.65, -1, 3, 1.83, 2, STEEL)
            b(0, 7, -2, 10, 12, 7, INK, material='studs')
            for y in (2, 12.8):
                b(0, y, -1, 11.7, 2, 8, STEEL)
                for i in range(-3, 4):
                    b(i*1.39, y, 3.1, .8, .75, .25, accent, rz=28)
            if name == 'Fusion':
                for d, z, col in [(12, 1, INK), (11.5, 1.7, STEEL), (10, 2, SKY),
                                   (9.4, 2.4, TEAL), (8, 2.6, INK)]:
                    disc(0, 7.45, z, d, 1, col)
                for i in range(12):
                    a = i*pi/6
                    b(5.35*sin(a), 7.45+5.35*cos(a), 2.4, 1, 1, .75, ICE, rz=-i*30)
                for i in range(3):
                    a = i*2*pi/3
                    gem(2.42*sin(a), 7.45+2.42*cos(a), 3.67, 1.68, [MINT, SKY, PINK][i])
                    b(.97*sin(a), 7.45+.97*cos(a), 3.3, .29, 2, .29, WHITE, rz=-120*i)
                gem(0, 15.88, 0, 3.72, SKY)
                star(0, 16.3, 2.85, 2.74, WHITE)
            else:
                for i in range(16):
                    x = 3.3*cos(i*.47)
                    z = 1.48*sin(i*.47)
                    y = 3.25+i*.58
                    for s in (-1, 1):
                        b(s*x, y, 3+s*z, 1.49, 1.49, 1.49, MINT if s == 1 else PINK, shape='ball')
                    if i%2 == 0:
                        b(0, y, 3, 2*(x*x+z*z)**.5, .34, .34, WHITE, ry=-degrees(atan2(z, x)))
                for s in (-1,1):
                    b(s*1.1, 15.4, 0, 2.6, 4.45, 2.2, PINK, rz=-s*43)
                    star(s*4.3, 16, 0, 1.8, MINT)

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

        elif name == 'Daily':
            present(0, 1, -1.18, 10.5, RED, GOLD)
            for s in (-1,1):
                present(5.89*s, 1, 3, 4.24, SKY if s>0 else LILAC, WHITE)
                present(6.7*s, 1, -2, 3, MINT, PINK)
                for i in range(5):
                    star(s*(2+i%2*2), 2+i*1.6, 4.17, 1.1, ROSE)
                star(s*5.7, 12.66, 0, 2.14, LEMON)
            for i in range(9):
                a = (i-4)*pi/10
                star(8*sin(a), 10.7+8*cos(a), -4, 1+i%2, RAINBOW[i%7])
            coin(0, 6.5, 4.9, 4.8)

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

        elif name == 'Leaders':
            for i,x in enumerate((-5.6, 0, 5.6)):
                col = [ICE, GOLD, OAK][i]
                height = [4.56, 7.54, 3.2][i]
                b(x, 1+height/2, 0, 5.45, height, 8, INK, material='studs')
                b(x, 1+height, 0, 5.53, .42, 8.1, col)
                disc(x, 1+height/2, 4.1, 2.9, .48, col)
                star(x, 1+height/2, 4.4, 2, WHITE)
                for s in (-1,1):
                    b(x+s*2.33, 1+height/2, 4.14, .38, height, .36, col)
            for y,d,h,c in [(9,5,.8,BRASS),(9.6,4,.52,LEMON),(10.3,2,1.2,GOLD),
                            (11.1,3,.68,BRASS),(11.9,5,1,GOLD),(13,7,1.3,GOLD),
                            (14.8,8,2.44,GOLD),(16.2,8.7,.54,LEMON),(16.5,7,.18,BRASS)]:
                drum(0, y, 0, d, h, c)
            star(0, 14.25, 4, 3.4, WHITE)
            for s in (-1,1):
                for i in range(8):
                    a = i*pi/7
                    b(s*(3.8+2*sin(a)), 13.9+1.6*cos(a), 0, 1.21, .71, 1, LEMON, rz=-s*degrees(a))
                for i in range(7):
                    x = 5.44+i*.44
                    y = 6+i*.93
                    b(x*s,y,1, .71,1.9,.67, BRASS, rz=-s*22)
                    b((x-.62)*s,y+.62,1, .91,1.91,.72, GOLD, rz=s*36)
                star(s*7.6,15,0,1.75,LEMON)
            star(0,18.44,0,2.54,LEMON)
