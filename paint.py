"""Distinct cold and hot sector geometry, depth-clipped sprites and instrument layers."""
from math import ceil
from world import DIR, CELLS, BOTS, ARMOR, AMMO, locate
from art import Canvas, W, H, VIEW, CX, CY, FOCAL, wall_texture, deck, drone, supply, effect

VIOLET = 53
ICE = {1:36,2:37,3:38,4:39,5:40,6:41,7:42,8:43,12:38,13:55,14:56,15:55,16:24,19:25}
FIRE = {1:44,2:45,3:46,4:47,5:48,6:49,7:50,8:51,13:31,14:32,15:34,16:15,
        19:18,22:52,23:53,24:16,25:18}


def ray(p,x):
    zone,px,py,d = p
    dx,dy = DIR[d]
    u = (x+.5-CX)/FOCAL
    vx,vy = dx-u*dy,dy+u*dx
    ax,ay = 1/abs(vx),1/abs(vy)
    tx,ty = ax*.5,ay*.5
    cells = set()
    while (zone,px,py) in CELLS and CELLS[zone,px,py] not in 'XY':
        cells.add((zone,px,py))
        side = tx<ty
        if side:
            z = tx
            tx += ax
            px += 1 if vx>0 else -1
        else:
            z = ty
            ty += ay
            py += 1 if vy>0 else -1
    tex = (.5+z*(vy if side else vx))%1
    door = CELLS.get((zone,px,py)) in ('X','Y')
    return z,min(63,int(64*tex)),(px+py)%4,door,cells


def gate(u,v):
    a = min(u,63-u)
    if a<5 or v<6 or v>58:
        return 0
    if a<10:
        return VIOLET if a<8 else 54
    if v in (9,10,52,53):
        return 53 if u%8<5 else 0
    if 24<v<40 and a>21:
        if (u-32)**2+(v-31)**2<11 or (30<=u<=33 and 31<=v<=36):
            return 0
        return 54 if a>23 and 26<v<39 else 52
    if a==31:
        return 0
    if (v+abs(32-u))%12<2:
        return 52
    return 30 if v%4 else 31


def texture(u,v,style,light):
    if style==3 and 12<u<51 and 14<v<47:
        x = min(u,63-u)
        if x<16 or v in (15,45):
            return light+2
        if 19<v<40:
            if x<20:
                return 1
            if (v-abs(32-u))%10<4:
                return 25 if light>=3 else 22
            return 0
        return 1
    return wall_texture(u,v,style,light)


def mapxy(p):
    return 5+3*p[1],4+3*p[2]


def instruments(c,p):
    zone,x,y,d = p
    ink = 24 if not zone else 16
    c.rect(4,3,47,38,0)
    c.rect(5,4,45,36,1)
    for cell,t in CELLS.items():
        if cell[0]==zone:
            c.rect(*mapxy(cell),3,3,VIOLET if t in 'XY' else 5)
    x,y = mapxy(p)
    c.rect(x,y,3,3,19)
    dx,dy = DIR[d]
    c.rect(x+dx*2+1,y+dy*2+1,1,1,19)
    c.rect(166,4,54,21,0)
    c.rect(166,4,2,21,ink)
    c.text(('01 / BRINE','02 / EMBER')[zone],194,7,ink,center=True)
    c.text(('NORTH','EAST','SOUTH','WEST')[d],194,16,9,center=True)
    c.rect(0,104,W,24,0)
    c.rect(0,104,W,1,ink)
    for x,label,col,width in [(3,'HP',15,66),(71,'AMMO',17,66),(139,'SCORE',24,82)]:
        c.rect(x,107,width,19,2)
        c.rect(x,107,2,19,col)
        c.text(label,x+5,114,col)


def room(p,base):
    c = Canvas()
    c.rows = [row.copy() for row in base.rows]
    depths,cells = [],set()
    for x in range(W):
        z,u,style,door,seen = ray(p,x)
        cells.update(seen)
        depths.append(z)
        half = 54/z
        light = 5 if z<.9 else 4 if z<1.6 else 3 if z<2.6 else 2 if z<4 else 1
        for y in range(max(0,ceil(CY-half)),min(VIEW,ceil(CY+half))):
            v = min(63,int(32+(y-CY)*32/half))
            c.rows[y][x] = gate(u,v) if door else texture(u,v,style,light)
    colors = FIRE if p[0] else ICE
    for y in range(VIEW):
        c.rows[y] = [colors.get(col,col) for col in c.rows[y]]
    instruments(c,p)
    return c,depths,len(cells)


def project(p,t,depths):
    zone,x,y,d = p
    a,b = DIR[d]
    i,tx,ty = locate(t)
    if i!=zone:
        return 'away'
    dx,dy = tx-x,ty-y
    z = a*dx+b*dy
    offset = a*dy-b*dx
    if z<1 or abs(offset)>z:
        return None
    size = int((92 if t=='9' else 86 if t in BOTS else 34)/z)
    left = round(CX+FOCAL*offset/z-size/2)
    top = CY-size//2 if t in BOTS else int(CY+51/z-size)
    mask = tuple(x for x in range(max(0,left),min(W,left+size)) if depths[x]>z)
    return (left,top,size,mask) if mask else None


def enemy(t,s):
    mode = 'kill' if s=='kill' else 'hit' if s.startswith('hit') else (
        'weak' if int(s[-1])<ARMOR[int(t)] else 'full')
    tile = drone(int(t)%3,mode)
    if mode=='kill':
        return tile
    if t in '6789':
        # The armoured group carries a violet visor and vented pauldrons.
        for j,row in enumerate(tile.rows):
            tile.rows[j] = [{27:52,28:53,29:54}.get(col,col) for col in row]
        for x in (4,62):
            tile.rect(x,36,14,10,0)
            tile.rect(x+1,37,12,6,52)
            for a in range(3):
                tile.rect(x+2+a*4,38,2,4,54)
    if t=='9':
        tile.poly(0,(22,3),(33,11),(40,0),(47,11),(58,3),(53,22),(27,22))
        tile.poly(17,(25,7),(34,14),(40,4),(46,14),(55,7),(51,20),(29,20))
        for x in (16,63):
            tile.disc(x,25,9,0)
            tile.disc(x,25,6,16)
            tile.disc(x,25,3,19)
    return tile


def keycard():
    c = Canvas(36,36)
    c.rect(1,7,34,23,0)
    c.rect(3,9,30,19,VIOLET)
    c.rect(4,12,28,5,30)
    c.rect(6,19,7,6,18)
    c.text('K',25,20,19)
    return c


def sprite(t,s,proj):
    c = Canvas()
    if t=='K' and s=='owned':
        c.rect(165,27,55,10,0)
        c.text('KEY ONLINE',193,29,54,center=True)
        return c
    if proj=='away' or s in ('gone','dead'):
        return c
    bot = t in BOTS
    if proj:
        left,top,size,mask = proj
        tile = enemy(t,s) if bot else keycard() if t=='K' else supply('A' if t in AMMO else 'H')
        for x in mask:
            for y in range(max(0,top),min(VIEW,top+size)):
                if (x<=51 and y<=41) or (x>=165 and y<=37):
                    continue
                c.rows[y][x] = tile.rows[(y-top)*tile.h//size][(x-left)*tile.w//size]
        if bot and size>=86 and abs(left+size//2-CX)<2 and s!='kill':
            n = int(s[-1])
            c.rect(86,17,52,9,0)
            c.text('F FIRE',89,19,19)
            for j in range(ARMOR[int(t)]):
                c.rect(116+5*j,19,4,5,15 if j<n else 4)
    if s!='kill':
        ink = (14 if t!='9' else 35) if bot else (VIOLET if t=='K' else 17 if t in AMMO else 24)
        c.rect(*mapxy(locate(t)),3,3,ink)
    return c


def overlay(mode):
    c = effect(mode if mode in ('bang','empty') else 'run')
    if mode in ('win','lose'):
        ink = 24 if mode=='win' else 15
        c.rect(21,43,182,46,0)
        c.rect(21,43,182,2,ink)
        c.rect(21,87,182,2,ink)
        c.text('GRID CLEAR' if mode=='win' else 'SIGNAL LOST',CX,52,ink,3,True)
        c.text('R TO RESTART',CX,74,9,1,True)
    messages = {'loot':('AMMO +6',17),'med':('REPAIRED',24),'found':('KEY ACQUIRED',54),
                'denied':('LOCKED / NEED KEY',35),'warp':('SECTOR LINKED',18),
                'warn':('TARGET LOCK',15),'seek':('FIND THE KEY',54),
                'here':('K / TAKE KEY',54),'ready':('O / OPEN GATE',54),
                'wrong':('FACE THE GATE',54)}
    if mode in messages:
        msg,ink = messages[mode]
        c.rect(73,4,78,11,0)
        c.text(msg,CX,7,ink,center=True)
    return c
