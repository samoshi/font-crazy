"""Pixel art primitives, vertical-panel wall textures, sentries and cannon."""
from math import sin, cos, pi
from collections import defaultdict

W, H, VIEW, CX, CY = 224, 128, 104, 112, 50
FOCAL = 108

TEXT = dict(zip('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ+-/!:',
    '75557 26227 71747 71717 55711 74717 74757 71111 75757 75717 '
    '25755 65656 34443 65556 74647 74644 34553 55755 72227 11152 55655 44447 57755 '
    '57775 25552 65644 25573 65655 34716 72222 55557 55552 55775 55255 55222 71247 '
    '02720 00700 11244 22202 02000'.split()))


class Canvas:
    def __init__(self,w=W,h=H):
        self.w,self.h = w,h
        self.rows = [[-1]*w for _ in range(h)]

    def rect(self,x,y,w,h,c):
        lo,hi = max(0,x),min(self.w,x+w)
        if hi<=lo:
            return
        row = [c]*(hi-lo)
        for j in range(max(y,0),min(y+h,self.h)):
            self.rows[j][lo:hi] = row

    def poly(self,c,*points):
        for y in range(max(0,min(p[1] for p in points)),min(self.h,max(p[1] for p in points))):
            xs = []
            for (x1,y1),(x2,y2) in zip(points,points[1:]+points[:1]):
                if min(y1,y2)<=y<max(y1,y2):
                    xs.append(round(x1+(y+.5-y1)*(x2-x1)/(y2-y1)))
            xs.sort()
            for a,b in zip(xs[::2],xs[1::2]):
                self.rect(a,y,b-a,1,c)

    def disc(self,x,y,r,c):
        for j in range(-r,r+1):
            w = round((r*r-j*j)**.5)
            self.rect(x-w,y+j,w*2+1,1,c)

    def text(self,msg,x,y,c,size=1,center=False):
        if center:
            x -= (len(msg)*4-1)*size//2
        for i,k in enumerate(msg):
            for j,b in enumerate(TEXT.get(k,'')):
                for col in range(3):
                    if int(b)&(4>>col):
                        self.rect(x+size*(i*4+col),y+size*j,size,size,c)

    def mirror(self):
        for row in self.rows:
            row[self.w//2:] = row[:self.w//2][::-1]

    def layers(self):
        # Merge identical horizontal runs vertically to keep glyf compact.
        runs = defaultdict(list)
        last = {}
        for y,row in enumerate(self.rows):
            x = 0
            active = {}
            while x < self.w:
                c = row[x]
                end = x+1
                while end<self.w and row[end]==c:
                    end += 1
                if c>=0:
                    key = c,x,end
                    if key in last:
                        box = last[key]
                        box[1] -= 8
                        box[3] += 8
                    else:
                        box = [x*8,(self.h-y-1)*8,(end-x)*8,8]
                        runs[c].append(box)
                    active[key] = box
                x=end
            last = active
        return [(c,[tuple(b) for b in boxes]) for c,boxes in runs.items()]


def outline(c, ink, depth=1, limits=None):
    """Add a contrasting rim around opaque pixels so sprites pop on every wall."""
    for _ in range(depth):
        solid = [[v>=0 for v in row] for row in c.rows]
        add = []
        for y in range(c.h):
            for x in range(c.w):
                if solid[y][x]:
                    continue
                if limits and not limits(x,y):
                    continue
                if ((y and solid[y-1][x]) or (y+1<c.h and solid[y+1][x]) or
                    (x and solid[y][x-1]) or (x+1<c.w and solid[y][x+1])):
                    add.append((x,y))
        for x,y in add:
            c.rows[y][x] = ink


def wall_texture(u,v,style,light):
    # Vertical ribs and panels keep runs tall and make each wall face distinct.
    edge = min(u,63-u)
    if v<2 or v>61:
        return 0
    if v<6 or v>57:
        return 0 if style==3 else 1
    if edge<2:
        return 1
    if edge<6:
        if v in (8,9,52,53):
            return 7 if edge==3 else 1
        return light+(2 if edge==2 else 0)
    if edge<9:
        return 0
    if v<10 or v>53:
        return light+1
    if style==1 and 25<=v<=29 and 14<=u<=49:
        return (25 if light>=3 else 22) if u%5<2 else 1
    if style==2 and 20<=v<=43 and 19<=u<=44:
        return 13 if u%6<2 else 2
    if style==3:
        if 28<=v<=46 and 29<=u<=34:
            return 1 if u%4 else light+1
        if u in (17,46):
            return 1
    if u%8<2:
        return light+1 if light>=3 else 1
    return light+int(u<32)


def gate(u,v):
    # Violet bulkhead door: bright frame, hazard light and dark centre seam.
    a = min(u,63-u)
    if a<3 or v<3 or v>60:
        return 53
    if a<5 or v in (3,4,59,60):
        return 54
    if a<7 or v in (5,6,57,58):
        return 52
    if v in (12,13,50,51):
        return 53 if u%8<6 else 0
    if 24<v<42:
        if (u-32)**2+(v-33)**2<12:
            return 0
        if 29<=u<=34 and 33<=v<=47:
            return 54
        return 52
    if a==25 or a==26:
        return 0
    if u%6<2:
        return 54 if light_band(v) else 52
    return 31


def light_band(v):
    return 16<=v<=20 or 44<=v<=48


def deck():
    c = Canvas()
    for y in range(VIEW):
        t = abs(y-CY)
        depth = 54/max(.25,t)
        ceiling = y<CY
        for x in range(W):
            side = (x-CX)*depth/FOCAL
            u = abs(side-round(side))
            v = abs(depth-round(depth))
            ink = (1 if ceiling else 2) + int(t>28)
            if v>.475 or u>.482:
                ink = 0
            elif v>.44 or u>.46:
                ink = 4 if t>25 else 2
            elif ceiling and .26<u<.35 and v<.36:
                ink = 24 if t>20 else 22
                if u<.32 and t>20:
                    ink = 25
            elif not ceiling and .36<u<.405 and v<.3:
                ink = 16 if t>24 else 12
            elif u<.23 and v<.25:
                ink -= 1
            c.rows[y][x] = ink
    return c


def drone(kind,mode):
    c = Canvas(80,80)
    if mode=='kill':
        for j in range(16):
            a = j*pi/8
            radius = 30+(j%3)*4
            c.poly(16,(36,34),(round(40+cos(a)*radius),round(40+sin(a)*radius)),(44,46))
        for x,y,r in [(40,40,19),(24,35,10),(56,48,9),(31,53,8)]:
            c.disc(x,y,r,17)
            c.disc(x,y,r-4,19)
        return c
    dark,mid,hot,rim = [(11,13,14,16),(31,32,34,35),(11,14,16,18)][kind]
    if mode=='hit':
        dark,mid,hot,rim = 13,16,18,19
    # Hooked claws, swept horns, serrated mechanical shell.
    c.poly(0,(22,35),(5,42),(0,56),(12,72),(10,56),(27,50))
    c.poly(mid,(22,39),(7,44),(3,56),(10,66),(7,54),(26,45))
    c.poly(rim,(5,47),(2,55),(6,60))
    c.poly(0,(29,26),(5,23),(2,2),(18,15),(35,15))
    c.poly(mid,(22,24),(7,21),(5,7),(14,17),(25,18))
    c.poly(rim,(6,8),(10,18),(14,17))
    c.poly(0,(25,55),(12,60),(19,79),(19,65),(32,62))
    c.poly(hot,(24,56),(14,61),(18,71),(17,63),(28,61))
    c.disc(40,38,31,0)
    c.disc(40,38,28,dark)
    c.disc(40,34,25,mid)
    c.disc(40,30,20,hot)
    c.poly(rim,(15,30),(25,15),(39,10),(31,17),(25,18))
    for y in [25,33,41]:
        c.poly(0,(21,y),(7,y+6),(11,y+12),(24,y+6))
        c.poly(hot,(20,y+2),(9,y+6),(13,y+8),(22,y+5))
    c.disc(40,34,21,0)
    c.disc(40,34,18,dark)
    c.disc(40,34,16,0)
    c.disc(40,34,13,27)
    c.disc(40,34,10,28)
    c.poly(0,(40,23),(35,34),(40,47),(45,34))
    c.poly(0,(15,27),(26,12),(40,19),(40,25),(25,23))
    c.poly(hot,(15,23),(28,11),(40,16),(40,22),(25,19))
    c.poly(rim,(21,19),(29,12),(39,16),(33,16))
    c.poly(0,(23,48),(40,53),(41,69),(27,62))
    for x,y in [(25,51),(31,54),(37,55)]:
        c.poly(9,(x,y),(x+5,y+1),(x+4,y+11))
    c.mirror()
    c.disc(34,30,3,19)
    if mode in ('hit','weak'):
        c.poly(0,(39,2),(30,14),(37,15),(25,26),(45,13),(38,12))
        c.poly(0,(60,37),(51,48),(60,44),(55,58),(67,42))
        c.rect(32,34,16,2,14)
    return c


def supply(obj):
    c = Canvas(36,36)
    ink = 24 if obj=='H' else 17
    c.rect(0,6,36,28,0)
    c.rect(2,8,32,24,ink)
    c.rect(4,11,28,19,2)
    if obj=='H':
        c.rect(15,13,6,15,ink)
        c.rect(10,18,16,5,ink)
    else:
        for x in (9,16,23):
            c.rect(x,16,4,11,ink)
            c.rect(x+1,14,2,2,19)
    return c


def cannon(c,recoil):
    y = 6 if recoil else 0
    # Plated gauntlets and a twin-bore pulse gun.
    c.poly(0,(58,104),(69,95),(81,94),(90,86),(112,86),(112,104))
    c.poly(11,(64,104),(76,96),(92,96),(100,104))
    c.poly(14,(67,104),(76,97),(84,97),(75,104))
    c.poly(16,(67,104),(76,96),(79,96),(70,104))
    c.poly(0,(75,104),(89,85+y),(95,77+y),(112,77+y),(112,104))
    c.poly(5,(80,104),(92,85+y),(103,86+y),(112,104))
    c.poly(7,(81,104),(92,86+y),(94,86+y),(86,104))
    c.poly(0,(84,104),(94,70+y),(98,66+y),(112,66+y),(112,104))
    c.poly(4,(87,104),(96,72+y),(100,69+y),(112,69+y),(112,104))
    c.poly(7,(87,104),(96,72+y),(101,68+y),(100,72+y),(91,104))
    c.poly(2,(91,104),(100,72+y),(104,72+y),(100,104))
    c.rect(108,61+y,4,12,0)
    c.rect(110,63+y,2,5,16)
    c.rect(97,64+y,4,8,0)
    c.rect(98,66+y,2,4,24)
    for i in range(4):
        c.rect(94-i*2,77+y+i*5,7,3,0)
        c.rect(94-i*2,77+y+i*5,6,1,8)
    c.poly(0,(94,104),(103,75+y),(112,75+y),(112,104))
    c.poly(5,(98,104),(105,77+y),(112,77+y),(112,104))
    c.poly(3,(100,104),(107,78+y),(112,78+y),(112,104))
    c.rect(106,82+y,6,18,0)
    for i in range(4):
        c.rect(108,84+y+4*i,4,2,24 if not recoil else 16)
    c.mirror()
    c.rect(0,104,W,H-104,-1)


def effect(mode):
    c = Canvas()
    if mode=='bang':
        for x in (99,125):
            for size,color in ((20,14),(15,16),(10,18),(6,19)):
                c.poly(color,(x,71),(x-size,58),(x-5,60),(x-9,62-size),
                       (x,55),(x+size,62-size),(x+7,61),(x+size,58))
                c.disc(x,62,size//3,color)
    cannon(c,mode=='bang')
    for s in (-1,1):
        c.rect(CX+6*s-2,CY-1,5,3,0)
        c.rect(CX-1,CY+6*s-2,3,5,0)
        c.rect(CX+6*s-1,CY,3,1,19)
        c.rect(CX,CY+6*s-1,1,3,19)
    if mode=='empty':
        c.rect(84,9,56,11,0)
        c.text('EMPTY',CX,12,17,center=True)
    return c
