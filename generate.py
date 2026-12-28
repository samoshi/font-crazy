"""Build the four sectors into one self-contained colour font."""
from pathlib import Path
from font_builder import Font
from logic import compile_font, states, EFFECTS, MAX, CARRY, TOKEN
from world import POSES, PACKS, BOTS, START, QCELLS
from paint import Canvas, W, VIEW, deck_canvas, room, project, sprite, overlay

HERE = Path(__file__).resolve().parent


def artwork():
    font = Font()
    glyphs = {}
    def draw_canvas(name, canvas, width=0, unique=False):
        rows = tuple(tuple(r) for r in canvas.rows)
        if not any(v>=0 for r in canvas.rows for v in r):
            return 'blank'
        # Object sprites keep one glyph per state so tests can read the state
        # from the shaped glyph name even when two drawings share pixels.
        key = (rows, width, name if unique else None)
        if key in glyphs:
            return glyphs[key]
        font.draw(name, canvas.layers(), width)
        glyphs[key] = name
        return name
    def add_composed(name, extra, canvas):
        font.add(name)
        layers = list(extra)
        for color, shapes in canvas.layers():
            key = tuple(shapes)
            if not key:
                continue
            if key not in font.parts:
                part = 'part'+str(len(font.parts))
                font.add(part, 0, key)
                font.parts[key] = part
            layers.append((font.parts[key], color))
        if layers:
            font.layers[name] = layers
    deck_layers = []
    for zone in range(4):
        name = 'deck'+str(zone)
        font.draw(name, deck_canvas(zone).layers())
        deck_layers.append(font.layers[name])
    views, view_of, scene, cache, counts = [], {}, {}, {}, []
    for p in POSES:
        view, depths, count = room(p)
        counts.append(count)
        key = (p[0], tuple(tuple(r) for r in view.rows))
        if key not in view_of:
            name = 'view'+str(len(view_of))
            view_of[key] = name
            add_composed(name, deck_layers[p[0]], view)
        views.append(view_of[key])
        for t in 'K'+PACKS+BOTS:
            if t=='Q':
                # Patroller: each state carries its cell, so project per state.
                modes = states(t)
                qids = {}
                for s in modes:
                    proj = project(p,t,depths,cell=QCELLS[s[-1]])
                    ck = (t,s,proj)
                    if ck not in cache:
                        cache[ck] = draw_canvas(f'objQv{len(cache)}{s}', sprite(t,s,proj), unique=True)
                    qids[s] = cache[ck]
                scene[p,t] = tuple(qids[s] for s in modes)
                continue
            proj = project(p,t,depths)
            ck = (t,proj)
            if ck not in cache:
                ids = {}
                modes = states(t) if t in BOTS else ('free','owned') if t=='K' else ('free','gone')
                for s in modes:
                    ids[s] = draw_canvas(f'obj{t}v{len(cache)}{s}', sprite(t,s,proj), unique=True)
                if t=='K':
                    cache[ck] = tuple(ids['owned'] if tok in CARRY else ids['free'] for tok in TOKEN)
                elif t in BOTS:
                    cache[ck] = tuple(ids[s] for s in states(t))
                else:
                    cache[ck] = (ids['free'], ids['gone'], ids['gone'])
            scene[p,t] = cache[ck]
    print('Ray cells',min(counts),max(counts),'start',counts[POSES.index(START)],
          'views',len(view_of),'of',len(POSES),flush=True)
    for i in range(11):
        for hurt in (False,True):
            if hurt and i==10:
                continue
            c = Canvas()
            if hurt:
                for x in (0,W-3):
                    c.rect(x,0,3,VIEW,13)
                c.rect(0,0,W,2,13)
                c.rect(0,102,W,2,13)
            c.text(f'{10*i:03}',27,109,15 if i<=3 else 9,3)
            font.draw(('hurt' if hurt else 'h')+str(i),c.layers())
    for i in range(13):
        c = Canvas()
        c.text(f'{i:02}',96,109,17 if i else 15,3)
        for j in range(12):
            c.rect(121+4*(j%3),110+4*(j//3),3,3,17 if j<i else 4)
        font.draw('b'+str(i),c.layers())
    for i in range(MAX+1):
        c = Canvas()
        c.text(f'{i*100:04}',170,109,24,3)
        font.draw('pts'+str(i),c.layers())
    for mode in EFFECTS:
        font.draw(mode,overlay(mode).layers(),W*8)
    return font,scene,views


if __name__ == '__main__':
    font = compile_font(*artwork())
    print(len(font.getGlyphOrder()),'glyphs',len(font['COLR'].ColorLayers),'colour glyphs')
    for ext in ('ttf','woff2'):
        font.flavor = None if ext=='ttf' else ext
        file = HERE/('Aftershock.'+ext)
        font.save(file)
        print(file.name,file.stat().st_size,flush=True)
