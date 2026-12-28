"""Four 15 by 12 sectors. Standing cells include sentry cells once cleared."""
MAPS = (
    (
        "###############",
        "#.....#########",
        "#.A.H.#########",
        "#.....#########",
        "###0#####.....#",
        "##.....##.B...#",
        "##..S...1...I.#",
        "##.....##.....#",
        "###2#####.....#",
        "##..########.##",
        "##K#########X##",
        "###############",
    ),
    (
        "###############",
        "#....##########",
        "#.D..##########",
        "#....##########",
        "###4###########",
        "###.###...#...#",
        "#.....#...5...#",
        "#...C.3.J.#...#",
        "#.....#...##6##",
        "#.....######.##",
        "##Y#########Z##",
        "###############",
    ),
    (
        "###############",
        "#########....##",
        "#########..F.##",
        "#########....##",
        "##########8#..#",
        "#######....#..#",
        "#.....7.L..9..#",
        "#..E..#....#..#",
        "#.....#....#N##",
        "##.#########.##",
        "##W#########U##",
        "###############",
    ),
    (
        "###############",
        "###############",
        "#######GQ.#####",
        "#########.#####",
        "#.....#....####",
        "#.....#....####",
        "#...M.P....R###",
        "#.....#....####",
        "#.....#########",
        "##.############",
        "##V############",
        "###############",
    ),
)
DIR = ((0,-1),(1,0),(0,1),(-1,0))
KEYS = 'wasdqefkor'
AMMO = 'ABCDEFG'
MED = 'HIJLM'
PACKS = AMMO+MED
BOTS = '0123456789NPQR'
ARMOR = (2,2,2,2,2,2,2,3,3,3,3,3,3,4)
GATES = 'XYZWUV'
# One simple patroller: Q toggles between these two CINDER cells each turn.
QCELLS = {'A':(3,8,2),'B':(3,9,2)}
CELLS = {(i,x,y):t for i,m in enumerate(MAPS) for y,row in enumerate(m)
         for x,t in enumerate(row) if t!='#'}
# Gate cells stay solid. Sentry cells are standable once dead, so they get poses.
FLOOR = [p for p,t in CELLS.items() if t not in GATES]
POSES = [(*p,d) for p in FLOOR for d in range(4)]
INDEX = {p:i for i,p in enumerate(POSES)}
TURNS = {'a':-1,'d':1}
STRAFES = {'w':0,'e':1,'s':2,'q':3}


def locate(t):
    return next(p for p,ch in CELLS.items() if ch==t)


def armor(t):
    return ARMOR[BOTS.index(t)]


START = (*locate('S'),0)


def step(p,delta=0):
    i,x,y,d = p
    dx,dy = DIR[(d+delta)%4]
    return (i,x+dx,y+dy)


def facing(p):
    return CELLS.get(step(p),'#')


def gate_dest(p):
    zone,x,y,d = p
    dx,dy = DIR[d]
    if y+dy != 10 or (zone,x+dx,y+dy) not in CELLS:
        return None
    # Forward gates sit in column 12, return gates in column 2.
    return (zone+1,2,9,0) if x+dx==12 else (zone-1,12,9,0)


def move(p,k,has_key=False):
    if k in TURNS:
        return (*p[:3],(p[3]+TURNS[k])%4)
    if k in STRAFES:
        t = step(p,STRAFES[k])
        if t in FLOOR:
            return (*t,p[3])
    if k=='o' and has_key and facing(p) in GATES:
        return gate_dest(p)
    return p


def near(p,t):
    i,x,y = locate(t)
    return p[0]==i and abs(p[1]-x)+abs(p[2]-y)==1
