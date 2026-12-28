"""Build the two sectors into one self-contained colour font."""
from pathlib import Path
from font_builder import Font
from logic import compile_font, states, EFFECTS, MAX
from world import POSES, PACKS, BOTS, START
from paint import Canvas, W, VIEW, deck, room, project, sprite, overlay

HERE = Path(__file__).resolve().parent


def artwork():
    font = Font()
    def draw(name,c,width=0):
        font.draw(name,c.layers(),width)
    cache,scene = {},{}
    base = deck()
    counts = []
    for i,p in enumerate(POSES):
        view,depths,count = room(p,base)
        counts.append(count)
        draw('view'+str(i),view)
        for t in 'K'+PACKS+BOTS:
            proj = project(p,t,depths)
            key = t,proj
            if key not in cache:
                ids = {}
                modes = states(t) if t in BOTS else ('free','owned') if t=='K' else ('free','gone')
                for s in modes:
                    name = f'obj{t}v{len(cache)}{s}'
                    draw(name,sprite(t,s,proj))
                    ids[s] = name
                if t=='K':
                    cache[key] = [ids['owned']]*4+[ids['free']]*3
                elif t in BOTS:
                    cache[key] = list(ids.values())
                else:
                    cache[key] = [ids['free'],ids['gone'],ids['gone']]
            scene[p,t] = cache[key]
    print('Ray cells',min(counts),max(counts),'start',counts[POSES.index(START)],flush=True)
    for i in range(11):
        for hurt in (False,True):
            if hurt and i==10:
                continue
            c = Canvas()
            if hurt:
                for x in (0,W-3):
                    c.rect(x,0,3,VIEW,14)
                c.rect(0,0,W,2,14)
                c.rect(0,102,W,2,14)
            c.text(f'{10*i:03}',27,109,15 if i<=3 else 9,3)
            draw(('hurt' if hurt else 'h')+str(i),c)
    for i in range(13):
        c = Canvas()
        c.text(f'{i:02}',96,109,17 if i else 15,3)
        for j in range(12):
            c.rect(121+4*(j%3),110+4*(j//3),3,3,17 if j<i else 4)
        draw('b'+str(i),c)
    for i in range(MAX+1):
        c = Canvas()
        c.text(f'{i*100:04}',170,109,24,3)
        draw('pts'+str(i),c)
    for mode in EFFECTS:
        draw(mode,overlay(mode),W*8)
    return font,scene


if __name__ == '__main__':
    font = compile_font(*artwork())
    print(len(font.getGlyphOrder()),'glyphs',len(font['COLR'].ColorLayers),'colour glyphs')
    for ext in ('ttf','woff2'):
        font.flavor = None if ext=='ttf' else ext
        file = HERE/('Aftershock.'+ext)
        font.save(file)
        print(file.name,file.stat().st_size,flush=True)
