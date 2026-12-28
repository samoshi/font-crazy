"""Two local grids. Walkable coordinates are (area, x, y), poses add heading."""
MAPS = (
    (
        "###############",
        "##0#1#####2#3##",
        "##....###....##",
        "#.....###.....#",
        "#.....###.....#",
        "#.##.#####.##.#",
        "#.##S.A...B##.#",
        "#.###.###.###.#",
        "#..H#.###.#I..#",
        "##.##.....##.##",
        "##K#########X##",
        "###############",
    ),
    (
        "###############",
        "##4#5#####6#7##",
        "##....###....##",
        "#.....#D#.....#",
        "##.##...##.##.#",
        "#C.####....##L#",
        "#..#J##.#######",
        "#....##.#....9#",
        "##.#.##.#.##.##",
        "##.#...E..#M.##",
        "##Y#8##########",
        "###############",
    ),
)
DIR = ((0,-1),(1,0),(0,1),(-1,0))
KEYS = 'wasdqefkor'
AMMO = 'ABCDE'
MED = 'HIJLM'
PACKS = AMMO+MED
BOTS = '0123456789'
ARMOR = (2,2,2,2,2,2,3,3,3,4)
CELLS = {(i,x,y):t for i,m in enumerate(MAPS) for y,row in enumerate(m)
         for x,t in enumerate(row) if t!='#'}
FLOOR = [p for p,t in CELLS.items() if t not in BOTS+'XY']
POSES = [(*p,d) for p in FLOOR for d in range(4)]
INDEX = {p:i for i,p in enumerate(POSES)}


def locate(t):
    return next(p for p,ch in CELLS.items() if ch==t)


START = (*locate('S'),0)


def step(p,delta=0):
    i,x,y,d = p
    dx,dy = DIR[(d+delta)%4]
    return (i,x+dx,y+dy)


def facing(p):
    return CELLS.get(step(p),'#')


def move(p,k,has_key=False):
    if k in 'ad':
        return (*p[:3],(p[3]+(1 if k=='d' else -1))%4)
    if k in 'wesq':
        t = step(p,'wesq'.index(k))
        if t in FLOOR:
            return (*t,p[3])
    if k=='o' and has_key and facing(p) in 'XY':
        area,x,y = locate('Y' if p[0]==0 else 'X')
        return (area,x,y-1,0)
    return p


def near(p,t):
    i,x,y = locate(t)
    return p[0]==i and abs(p[1]-x)+abs(p[2]-y)==1
