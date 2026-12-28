"""Compile the four-sector machine into OpenType rlig with fontTools feaLib."""
from collections import defaultdict
from world import (KEYS, BOTS, ARMOR, PACKS, AMMO, MED, POSES, START, INDEX,
                   GATES, QCELLS, CELLS, STRAFES, locate, facing, move, near,
                   gate_dest, armor, DIR, step)

# One command spans these slots after position and key have resolved.
MAG = 2+len(PACKS)
BOT = MAG+1
HIT = BOT+len(BOTS)
RISK, HP, SCORE, END, SIZE = range(HIT+1,HIT+6)
MAX = sum(ARMOR)
BOSS = BOTS[-1]
CARRY = ['card','got','cross','wrongO','bumpKey']
FREE = ['noCard','locked','noKey','bump']
TOKEN = CARRY+FREE
EFFECTS = ['run','lose','win','bang','empty','loot','med','found','denied',
           'warp','warn','seek','here','ready','wrong','block']


def group(names):
    return '['+' '.join(names)+']'


def sub(left, right=None):
    return 'sub '+left+('' if right is None else ' by '+right)


def match(index, src, dst, context, hold='@pos'):
    # Logical columns 0..SIZE-1 are this command. Negative columns are the last.
    # Slot 0 always holds a pose or a blocked pose, so crossing it uses @hold.
    if min(context) < 0 < index and 0 not in context:
        context = {0:hold, **context}
    left = ' '.join(context.get(j,'@reg') for j in range(min(context),index))
    return sub((left+' ' if left else '')+src+"'",dst)


def pose(p):
    return 'p'+str(INDEX[p])


def bpname(i):
    # Marker for a blocked pose: same cell and facing as pose i, plus the fact
    # that a living sentry refused the step this turn.
    return 'bp'+str(i)


def states(t):
    m = armor(t)
    if t=='Q':
        # Patroller states carry their cell letter so sprites and blocking follow it.
        return ['deadA','killA','deadB','killB']+[s+str(i)+c
                for c in 'AB' for i in range(1,m+1)
                for s in ('live','hit') if s=='live' or i<m]
    return ['dead','kill']+[s+str(i) for i in range(1,m+1)
                            for s in ('live','hit') if s=='live' or i<m]


def default_state(t):
    return 'eQlive'+str(armor(t))+'A' if t=='Q' else 'e'+t+'live'+str(armor(t))


def program(font,scene,views):
    lines = ['languagesystem DFLT dflt;', 'languagesystem latn dflt;']
    def declare(name,items):
        names = list(items)
        assert names, name
        for g in names:
            if not g.startswith('@') and g not in font.outlines:
                font.add(g)
        lines.append('@'+name+' = '+group(names)+';')

    def lookup(name,rules=None):
        if rules is None:
            lines.append('  lookup '+name+';')
            return
        lines.append('lookup '+name+' {')
        lines.extend('  '+r+';' for r in rules)
        lines.append('} '+name+';')

    objects = [(1,'K')]+list(enumerate(PACKS,2))+list(enumerate(BOTS,BOT))

    declare('keys',['key'+k for k in KEYS])
    declare('moves',['mv'+k for k in KEYS])
    declare('pos',map(pose,POSES))
    declare('door',[pose(p) for p in POSES if facing(p) in GATES])
    declare('doorpair',[g for p in POSES if facing(p) in GATES
                        for g in (pose(p),bpname(INDEX[p]))])
    declare('bpp',[bpname(i) for i in range(len(POSES))])
    declare('hold',['@pos','@bpp'])
    for i in range(len(POSES)):
        declare('pair'+str(i),[pose(POSES[i]),bpname(i)])
    declare('carry',CARRY)
    declare('token',['@carry']+FREE)
    declare('bump',['bump','bumpKey'])
    declare('use',['keep','take','open'])
    declare('act',['rest','trigger'])
    declare('fired',['fire'+str(i) for i in range(12)])
    declare('bullets',['b'+str(i) for i in range(13)]+['@fired','dry'])
    declare('health',[f'h{i}' for i in range(11)]+[f'hurt{i}' for i in range(10)])
    declare('scores',[f'pts{i}' for i in range(MAX+1)])
    declare('events',['miss','hit','bump'])
    declare('risk',['safe','alert','shock','burn'])
    declare('flags',['run','win','lose','skip'])

    for t in PACKS+'K':
        declare('on'+t,[pose(p) for p in POSES if p[:3]==locate(t)])
    for t in PACKS:
        declare('pack'+t,[t+'free',t+'new',t+'gone'])
    for t in BOTS:
        declare('enemy'+t,['e'+t+s for s in states(t)])
        declare('alive'+t,['e'+t+s for s in states(t) if s.startswith(('live','hit'))])
        declare('hits'+t,['e'+t+s for s in states(t) if s.startswith(('hit','kill'))])
        declare('near'+t,[pose(p) for p in POSES if near(p,t)])
        if t=='Q':
            declare('aimQa',[pose(p) for p in POSES if step(p)==QCELLS['A']])
            declare('aimQb',[pose(p) for p in POSES if step(p)==QCELLS['B']])
            # A blocked step rests beside the cell that refused it. No fixed
            # sentry stands beside a patrol cell, so a blocked pose near one
            # always means the patroller stopped the player, and the patrol
            # then holds its cell as the rules say.
            around = {(z,x+dx,y+dy) for z,x,y in QCELLS.values() for dx,dy in DIR}
            around &= set(CELLS)
            others = {locate(u) for u in BOTS if u!='Q'}
            for c in around:
                for dx,dy in DIR:
                    assert (c[0],c[1]+dx,c[2]+dy) not in others
            declare('atQ',[pose(p) for p in POSES if p[:3] in QCELLS.values()]+
                          [bpname(INDEX[p]) for p in POSES if p[:3] in around])
            alive = ['e'+t+s for s in states(t) if s.startswith(('live','hit'))]
            declare('aliveQa',[g for g in alive if g.endswith('A')])
            declare('aliveQb',[g for g in alive if g.endswith('B')])
        else:
            declare('aim'+t,[pose(p) for p in POSES if facing(p)==t])
            declare('at'+t,[pose(p) for p in POSES if p[:3]==locate(t)])
    lineup = ['@pos','@token']+['@pack'+t for t in PACKS]+['@bullets']+[
        '@enemy'+t for t in BOTS]+['@events','@risk','@health','@scores','@flags']
    assert len(lineup)==SIZE
    raw = [t+'free' for t in PACKS]+[default_state(t) for t in BOTS]+['strike','hazard','life','count','gate']
    # @reg excludes poses: wildcards that cross slot 0 name @pos or @hold.
    declare('reg',lineup[1:]+raw+['@act','drop','unused','boost','minus1','minus2','bonus'])
    # Dispatch to small local transition tables instead of trying every pose.
    blocks = [POSES[i:i+24] for i in range(0,len(POSES),24)]
    for i,block in enumerate(blocks):
        declare(f'blockp{i}',[g for p in block for g in (pose(p),bpname(INDEX[p]))])
        lookup(f'T{i}',[sub('@pair'+str(INDEX[p])+' '+'@reg '*33+"@moves'",
                               group(pose(move(p,k)) for k in KEYS)) for p in block])
    lines.append('feature rlig {')
    lookup('Restart',["rsub @keys' [keyr unused] by unused"])
    actions = {'o':'open','k':'take'}
    lookup('Commands',[sub('key'+k,'mv'+k+' '+actions.get(k,'keep')+' '+
                           ('trigger' if k=='f' else 'rest')) for k in KEYS])
    # Key commands still hold their placeholder names here, so expand those too.
    lookup('Expand',[sub(g,g+' '+' '.join(raw[:len(PACKS)])) for g in TOKEN+['keep','take','open']]+
           [sub(k,k+' '+' '.join(raw[len(PACKS):])) for k in ('rest','trigger')])

    # The whole turn resolves in one left-to-right pass: pose (with blocked
    # entry), token, pickups, magazine, sentries and the hit flag. Every rule
    # reads only registers already settled to its left or in the last command.
    def step_rules():
        # Slot 0: pose. A gate opens first, then blocked strafes, then moves.
        for p in POSES:
            if facing(p) in GATES:
                yield sub('@pair'+str(INDEX[p])+" @carry "+'@reg '*32+"mvo'",
                          pose(gate_dest(p)))
        for j,t in enumerate(BOTS,BOT):
            cells = [(QCELLS['A'],'@aliveQa'),(QCELLS['B'],'@aliveQb')] if t=='Q' \
                else [(locate(t),'@alive'+t)]
            for cell,alive in cells:
                for q in POSES:
                    for k,delta in STRAFES.items():
                        if step(q,delta)==cell:
                            yield sub('@pair'+str(INDEX[q])+' '+'@reg '*(j-1)+alive+
                                      ' '+'@reg '*(33-j)+"mv"+k+"'",bpname(INDEX[q]))
        for i in range(len(blocks)):
            yield f"sub @blockp{i} {'@reg '*33}@moves' lookup T{i}"
        yield sub("@moves'",pose(START))
        # Slot 1: token.
        yield sub('@carry '+'@reg '*32+"@bpp keep'",'bumpKey')
        yield sub('@reg '*33+"@bpp keep'",'bump')
        yield sub('@doorpair @carry '+'@reg '*32+"@pos open'",'cross')
        yield sub('@hold @carry '+'@reg '*32+"@pos open'",'wrongO')
        yield sub('@hold @carry '+'@reg '*32+"@pos @use'",'card')
        yield sub("@onK take'",'got')
        yield sub("@door open'",'locked')
        yield sub("[take open]'",'noKey')
        yield sub("keep'",'noCard')
        # Slots 2 to 13: pickups.
        for j,t in enumerate(PACKS,2):
            yield match(j,t+'free',t+'gone',{j-SIZE:f'[{t}new {t}gone]'},'@hold')
            yield match(j,t+'free',t+'new',{0:'@on'+t},'@hold')
        # Slot 14: magazine. An ammo pickup while resting refills at once.
        for n in range(13):
            old = group(['b'+str(n)]+(['fire'+str(n)] if n<12 else [])+(['dry'] if n==0 else []))
            for j,t in enumerate(AMMO,2):
                yield match(MAG,'rest',f'b{min(12,n+6)}',{j:t+'new',MAG-SIZE:old},'@hold')
            values = [f'b{n}',f'fire{n-1}' if n else 'dry']
            yield match(MAG,'[rest trigger]',group(values),{MAG-SIZE:old},'@hold')
        yield sub("@act'",'b4')
        # Slots 15 to 28: sentries.
        for j,t in enumerate(BOTS,BOT):
            e = 'e'+t
            last = j-SIZE
            src = default_state(t)
            m = armor(t)
            if t=='Q':
                # Dead stays dead at its cell; alive toggles cells unless the
                # player blocks a patrol cell, and a shot stops it in place.
                yield match(j,src,e+'deadA',{last:f'[{e}killA {e}deadA]'},'@hold')
                yield match(j,src,e+'deadB',{last:f'[{e}killB {e}deadB]'},'@hold')
                for ci,co in (('A','B'),('B','A')):
                    for n in range(1,m+1):
                        prev = group([e+f'live{n}{ci}']+([e+f'hit{n}{ci}'] if n<m else []))
                        yield match(j,src,e+(f'kill{ci}' if n==1 else f'hit{n-1}{ci}'),
                                    {last:prev,0:'@aimQ'+ci.lower(),MAG:'@fired'},'@hold')
                        yield match(j,src,e+f'live{n}{ci}',{last:prev,0:'@atQ'},'@hold')
                        yield match(j,src,e+f'live{n}{co}',{last:prev},'@hold')
                continue
            yield match(j,src,e+'dead',{last:f'[{e}kill {e}dead]'},'@hold')
            for n in range(1,m+1):
                prev = group([e+'live'+str(n)]+([e+'hit'+str(n)] if n<m else []))
                yield match(j,src,e+('kill' if n==1 else 'hit'+str(n-1)),
                            {last:prev,0:'@aim'+t,MAG:'@fired'},'@hold')
                yield match(j,src,e+'live'+str(n),{last:prev},'@hold')
        # Slot 29: hit flag.
        for j,t in enumerate(BOTS,BOT):
            yield match(HIT,'strike','hit',{j:'@hits'+t},'@hold')
        yield sub("strike' by miss")
    lookup('Step',step_rules())

    # Put blocked poses back to their resting pose before the readouts run.
    lookup('Unblock',[sub(bpname(i)+"'",pose(p)) for i,p in enumerate(POSES)])

    # Risk and the health event share a pass; damage and score follow in order.
    def ambush():
        # The patroller never retaliates: only fixed sentries raise an alarm.
        for j,t in enumerate(BOTS,BOT):
            if t=='Q':
                continue
            yield match(RISK,'hazard','burn' if t==BOSS else 'shock',
                        {-SIZE:'@near'+t,0:'@near'+t,j:'@alive'+t})
        for j,t in enumerate(BOTS,BOT):
            if t=='Q':
                continue
            yield match(RISK,'hazard','alert',{0:'@near'+t,j:'@alive'+t})
        yield sub("hazard'",'safe')
        yield sub("shock life'",'minus1')
        yield sub("burn life'",'minus2')
        for j,t in enumerate(MED,2+len(AMMO)):
            yield match(HP,'life','boost',{j:t+'new'})
    lookup('Ambush',ambush())

    def health():
        for n in range(11):
            prev = group([f'h{n}']+([f'hurt{n}'] if n<10 else []))
            values = [f'h{n}',f'h{min(10,n+4)}',f'hurt{max(0,n-1)}',f'hurt{max(0,n-2)}']
            yield match(HP,'[life boost minus1 minus2]',group(values),{HP-SIZE:prev})
        yield sub("life' by h10")
    lookup('Damage',health())

    lookup('Bonus',[match(SCORE,'count','bonus',{HIT:'hit'})])
    def points():
        for n in range(MAX+1):
            yield match(SCORE,'[count bonus]',f'[pts{n} pts{min(MAX,n+1)}]',{SCORE-SIZE:f'pts{n}'})
        yield sub("count' by pts0")
        yield match(END,'gate','skip',{-1:'[win lose skip]'})
        yield "sub [h0 hurt0] @scores gate' by lose"
        yield f"sub pts{MAX} gate' by win"
        yield sub("gate'",'run')
    lookup('Points',points())
    lookup('History',["sub run' @pos by skip"])
    lookup('Mask',["sub @pos' "+'@reg '*(SIZE-2)+'skip by drop']+
           ["sub drop "+g+"' by drop" for g in lineup[1:-1]+['skip']])
    lookup('Sweep',['sub drop by NULL','sub unused by NULL'])
    lookup('Effects',[match(END,'run','block',{1:'@bump'})]+
           [match(END,'run',dst,{slot:src}) for slot,src,dst in [
               (MAG,'@fired','bang'),(MAG,'dry','empty'),(1,'got','found'),(1,'cross','warp'),
               (1,'locked','denied'),(1,'noKey','seek'),(1,'wrongO','wrong'),(RISK,'alert','warn')]]
           +[match(END,'run','loot' if t in AMMO else 'med',{j:t+'new'})
             for j,t in enumerate(PACKS,2)]
           +[match(END,'run','here',{0:'@onK',1:'noCard'}),
             match(END,'run','ready',{0:'@door',1:'@carry'}),
             match(END,'run','denied',{0:'@door',1:'noCard'})])

    # Project from the farthest slot back: each pass sees only registers behind
    # the pose, so its wildcard stays the small @reg class and fits one lookup.
    def project(j,t):
        sets = defaultdict(list)
        for p in POSES:
            sets[tuple(scene[p,t])].append(pose(p))
        for out,poses in sets.items():
            left = group(poses)+(' @reg'*(j-1))
            yield f"sub {left} {lineup[j]}' by {group(out)}"
    for j,t in reversed(objects):
        lookup('P'+t,project(j,t))
    lookup('Readout',[sub(pose(p),views[n]) for n,p in enumerate(POSES)]+
           [sub('fire'+str(n),'b'+str(n)) for n in range(12)]+[sub('dry','b0')])
    lines.append('} rlig;')
    return '\n'.join(lines)


def compile_font(font,scene,views):
    code = program(font,scene,views)
    # Group glyphs by class so each class coverage is one compact range:
    # register classes, then poses in index order, then keys and artwork.
    decls = {}
    for line in code.splitlines():
        if line.startswith('@'):
            name, rest = line[1:].split(' = ',1)
            decls[name] = rest.rstrip(';').strip('[]').split()
    def flat(name):
        out = []
        for g in decls[name]:
            out.extend(flat(g[1:]) if g.startswith('@') else [g])
        return out
    def drawing(name):
        return name.startswith(('view','obj','part','key','mv')) or name in (
            'blank','keep','take','open','bang','empty','loot','med','found','denied',
            'warp','warn','seek','here','ready','wrong','block')
    front = list(dict.fromkeys(['.notdef','blank']+flat('reg')+flat('pos')+flat('bpp')))
    back = sorted((n for n in font.outlines if n not in set(front)),key=drawing)
    font.outlines = {name:font.outlines[name] for name in front+back}
    cmap = {ord(c):'key'+k for k in KEYS for c in (k,k.upper())}
    return font.compile(cmap,code,'Aftershock')
