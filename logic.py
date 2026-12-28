"""Compile the two-area machine into OpenType rlig with fontTools feaLib."""
from collections import defaultdict
from world import (KEYS, BOTS, ARMOR, PACKS, AMMO, MED, POSES, START, INDEX,
                   locate, facing, move, near)


def group(names):
    return '['+' '.join(names)+']'


def sub(left, right):
    return 'sub '+left+' by '+right


def match(index, src, dst, context):
    # Logical columns 0..27 are this command. Negative columns are the last.
    left = ' '.join(context.get(j,'@reg') for j in range(min(context),index))
    return sub(left+' '+src+"'",dst)


# One command spans these slots after position and key have resolved.
MAG = 2+len(PACKS)
BOT = MAG+1
HIT = BOT+len(BOTS)
RISK, HP, SCORE, END, SIZE = range(HIT+1,HIT+6)
MAX = sum(ARMOR)
EFFECTS = ['run','lose','win','bang','empty','loot','med','found','denied',
           'warp','warn','seek','here','ready','wrong']


def pose(p):
    return 'p'+str(INDEX[p])


def states(t):
    return ['dead','kill']+[s+str(i) for i in range(1,ARMOR[int(t)]+1)
                            for s in ('live','hit') if s=='live' or i<ARMOR[int(t)]]


def program(font,scene):
    lines = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;']
    def declare(name,items):
        names = list(items)
        assert names, name
        for g in names:
            if not g.startswith('@') and g not in font.outlines:
                font.add(g)
        lines.append('@'+name+' = '+group(names)+';')

    def lookup(name,rules):
        lines.append('lookup '+name+' {')
        lines.extend('  '+r+';' for r in rules)
        lines.append('} '+name+';')

    declare('keys',['key'+k for k in KEYS])
    declare('moves',['mv'+k for k in KEYS])
    declare('pos',map(pose,POSES))
    declare('door',[pose(p) for p in POSES if facing(p) in 'XY'])
    declare('carry',['card','got','cross','wrongO'])
    declare('token',['@carry','noCard','locked','noKey'])
    declare('use',['keep','take','open'])
    declare('act',['rest','trigger'])
    declare('fired',['fire'+str(i) for i in range(12)])
    declare('bullets',['b'+str(i) for i in range(13)]+['@fired','dry'])
    declare('health',[f'h{i}' for i in range(11)]+[f'hurt{i}' for i in range(10)])
    declare('scores',[f'pts{i}' for i in range(MAX+1)])
    declare('events',['miss','hit'])
    declare('risk',['safe','alert','shock','burn'])
    declare('flags',['run','win','lose','skip'])
    for t in PACKS+'K':
        declare('on'+t,[pose(p) for p in POSES if p[:3]==locate(t)])
    for t in PACKS:
        declare('pack'+t,[t+'free',t+'new',t+'gone'])
    for t in BOTS:
        declare('enemy'+t,['e'+t+s for s in states(t)])
        declare('alive'+t,['e'+t+s for s in states(t)[2:]])
        declare('hits'+t,['e'+t+s for s in states(t) if s.startswith(('hit','kill'))])
        declare('near'+t,[pose(p) for p in POSES if near(p,t)])
        declare('aim'+t,[pose(p) for p in POSES if facing(p)==t])
    lineup = ['@pos','@token']+['@pack'+t for t in PACKS]+['@bullets']+[
        '@enemy'+t for t in BOTS]+['@events','@risk','@health','@scores','@flags']
    assert len(lineup)==SIZE
    raw = ['grab'+t for t in PACKS]+['read'+t for t in BOTS]+['strike','hazard','life','count','gate']
    declare('reg',lineup+raw+['@act','drop','unused','refill','boost','minus1','minus2','bonus'])
    # Dispatch to a small local transition table instead of trying all 480
    # headings on each input. Nested lookups are outside the feature list.
    blocks = [POSES[i:i+22] for i in range(0,len(POSES),22)]
    for i,block in enumerate(blocks):
        declare(f'block{i}',map(pose,block))
        lookup(f'Walk{i}',[sub(pose(p)+" @token @act @moves'",group(pose(move(p,k)) for k in KEYS))
                          for p in block])
    lines.append('feature rlig {')
    lookup('Restart',["rsub @keys' [keyr unused] by unused"])
    actions = {'o':'open','k':'take'}
    lookup('Commands',[sub('key'+k,'mv'+k+' '+actions.get(k,'keep')+' '+
                           ('trigger' if k=='f' else 'rest')) for k in KEYS])

    # The walk and latch share one forward pass. O reads the PREVIOUS card
    # and doorway before changing the area and depositing us facing away.
    def walk():
        for p in POSES:
            if facing(p) in 'XY':
                yield sub(pose(p)+" @carry @act mvo'",pose(move(p,'o',True)))
        for i in range(len(blocks)):
            yield f"sub @block{i} @token @act @moves' lookup Walk{i}"
        yield sub("@moves'",pose(START))
        yield "sub @door @carry @act @pos open' by cross"
        yield "sub @carry @act @pos open' by wrongO"
        yield "sub @carry @act @pos @use' by card"
        yield "sub @onK take' by got"
        yield "sub @door open' by locked"
        yield "sub [take open]' by noKey"
        yield "sub keep' by noCard"
    lookup('Walk',walk())
    lookup('Expand',[sub(g,g+' '+' '.join(raw[:len(PACKS)])) for g in
                     ('card','got','cross','wrongO','noCard','locked','noKey')]+
           [sub(k,k+' '+' '.join(raw[len(PACKS):])) for k in ('rest','trigger')])

    for j,t in enumerate(PACKS,2):
        src = 'grab'+t
        lookup('Take'+t,[match(j,src,t+'gone',{j-SIZE:f'[{t}new {t}gone]'}),
                         match(j,src,t+'new',{0:'@on'+t}),sub(src+"'",t+'free')])

    # Resolve each event once, then use a class substitution to compute all
    # possible results for a particular old value with one backtrack match.
    lookup('Refill',[match(MAG,'rest','refill',{j:t+'new'}) for j,t in enumerate(AMMO,2)])
    def magazine():
        for n in range(13):
            old = group(['b'+str(n)]+(['fire'+str(n)] if n<12 else [])+(['dry'] if n==0 else []))
            values = [f'b{n}',f'fire{n-1}' if n else 'dry',f'b{min(12,n+6)}']
            yield match(MAG,'[rest trigger refill]',group(values),{MAG-SIZE:old})
        yield sub("@act'",'b4')
    lookup('Magazine',magazine())

    for j,t in enumerate(BOTS,BOT):
        e = 'e'+t
        last = j-SIZE
        def bot(dst,ctx):
            return match(j,'read'+t,e+dst,ctx)
        def resolve():
            yield bot('dead',{last:f'[{e}kill {e}dead]'})
            for n in range(1,ARMOR[int(t)]+1):
                prev = group([e+'live'+str(n)]+([e+'hit'+str(n)] if n<ARMOR[int(t)] else []))
                yield bot('kill' if n==1 else 'hit'+str(n-1),
                          {last:prev,0:'@aim'+t,MAG:'@fired'})
                yield bot('live'+str(n),{last:prev})
            yield sub('read'+t+"'",e+'live'+str(ARMOR[int(t)]))
        lookup('Sentry'+t,resolve())

    # Fold all hit signals into one bit before adding points. No two enemies
    # can share a target cell or attack square on these grids.
    lookup('Hits',[match(HIT,'strike','hit',{j:'@hits'+t}) for j,t in enumerate(BOTS,BOT)]
           +["sub strike' by miss"])
    def attack():
        for j,t in enumerate(BOTS,BOT):
            nearby = {0:'@near'+t,j:'@alive'+t}
            yield match(RISK,'hazard','burn' if t=='9' else 'shock',
                        {-SIZE:'@near'+t,**nearby})
            yield match(RISK,'hazard','alert',nearby)
        yield "sub hazard' by safe"
    lookup('Ambush',attack())

    lookup('HealthEvent',["sub shock life' by minus1","sub burn life' by minus2"]+
           [match(HP,'life','boost',{j:t+'new'}) for j,t in enumerate(MED,2+len(AMMO))])
    def health():
        for n in range(11):
            prev = group([f'h{n}']+([f'hurt{n}'] if n<10 else []))
            values = [f'h{n}',f'h{min(10,n+4)}',f'hurt{max(0,n-1)}',f'hurt{max(0,n-2)}']
            yield match(HP,'[life boost minus1 minus2]',group(values),{HP-SIZE:prev})
        yield "sub life' by h10"
    lookup('Damage',health())

    lookup('Bonus',[match(SCORE,'count','bonus',{HIT:'hit'})])
    def points():
        for n in range(MAX+1):
            yield match(SCORE,'[count bonus]',f'[pts{n} pts{min(MAX,n+1)}]',{SCORE-SIZE:f'pts{n}'})
        yield "sub count' by pts0"
    lookup('Points',points())
    lookup('Outcome',[match(END,'gate','skip',{-1:'[win lose skip]'}),
                      "sub [h0 hurt0] @scores gate' by lose",
                      f"sub pts{MAX} gate' by win","sub gate' by run"])
    lookup('History',["sub run' @pos by skip"])
    lookup('Mask',["sub @pos' "+'@reg '*(SIZE-2)+'skip by drop']+
           ["sub drop "+g+"' by drop" for g in lineup[1:-1]+['skip']])
    lookup('Sweep',['sub drop by NULL','sub unused by NULL'])
    lookup('Effects',[match(END,'run',dst,{slot:src}) for slot,src,dst in [
        (MAG,'@fired','bang'),(MAG,'dry','empty'),(1,'got','found'),(1,'cross','warp'),
        (1,'locked','denied'),(1,'noKey','seek'),(1,'wrongO','wrong'),(RISK,'alert','warn')]
        +[(j,t+'new','loot' if t in AMMO else 'med') for j,t in enumerate(PACKS,2)]]+
        [match(END,'run','here',{0:'@onK',1:'noCard'}),
         match(END,'run','ready',{0:'@door',1:'@carry'}),
         match(END,'run','denied',{0:'@door',1:'noCard'})])

    # Only one frame remains. Replace farthest slots first so the numeric
    # registers between the pose and current slot can still be matched.
    objects = [(1,'K')]+list(enumerate(PACKS,2))+list(enumerate(BOTS,BOT))
    for j,t in reversed(objects):
        sets = defaultdict(list)
        for p in POSES:
            sets[tuple(scene[p,t])].append(pose(p))
        lookup('Project'+t,[match(j,lineup[j],group(out),{0:group(poses)})
                            for out,poses in sets.items()])
    lookup('Readout',[sub(pose(p),'view'+str(n)) for n,p in enumerate(POSES)]+
           [sub('fire'+str(n),'b'+str(n)) for n in range(12)]+[sub('dry','b0')])
    lines.append('} rlig;')
    return '\n'.join(lines)


def compile_font(font,scene):
    code = program(font,scene)
    # Keep register IDs in a single range. Long wildcard backtracks no
    # longer search the scattered IDs of the pre-drawn instrument glyphs.
    def drawing(name):
        return name.startswith(('view','obj','part','key','mv')) or name in (
            'keep','take','open','bang','empty','loot','med','found','denied',
            'warp','warn','seek','here','ready','wrong')
    names = sorted(font.outlines,key=drawing)
    font.outlines = {name:font.outlines[name] for name in names}
    cmap = {ord(c):'key'+k for k in KEYS for c in (k,k.upper())}
    return font.compile(cmap,code,'Dead Circuit Aftershock')
