"""TrueType outlines, overlay layers and the shared colour palette."""
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.colorLib.builder import buildCOLR, buildCPAL
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

# 0 to 35: base artwork colours. 36 to 72: four sector ramps and violet accents.
COLORS = """
070812 0e1020 161a2e 20243c 2e354e 414c64 606e84 8599aa b4c9cf f3f2d9
260f21 47162c 762138 af293b eb3c38 ff6436 ff993e ffc557 fff191 ffffe5
0a202b 0b3944 0e656f 13a39e 37e7cc a7ffed 354228 83ba38 cdf947 f4ffaf
211535 392045 6d3060 a9446a e5577e ff95a0
08131f 102436 19394d 24576b 378398 57a9ae 83c7cc b4e9e9
180e22 311329 561f38 7e2740 a93c43 c95e46 ef9263 ffc383
5e36ab a877ff e2caff 49cdff 2769ff
07160f 0d261a 143a26 1c5234 2a7048 439460 6fc488 a9f0b4
120b24 20123d 321d5c 472a82 5f3da8 7f5ecf a58ae8 cbbcf7
""".split()


class Font:
    def __init__(self):
        self.outlines, self.metrics, self.layers, self.parts = {}, {}, {}, {}
        self.add('.notdef')
        self.add('blank')

    def add(self, name, width=0, shapes=()):
        pen = TTGlyphPen(None)
        x0 = 0
        for x,y,w,h in shapes:
            x0 = min(x0,x) if pen.points else x
            pen.moveTo((x,y))
            for p in ((x,y+h),(x+w,y+h),(x+w,y)):
                pen.lineTo(p)
            pen.closePath()
        self.outlines[name] = pen.glyph()
        self.metrics[name] = (width, x0)

    def draw(self, name, boxes, width=0):
        self.add(name, width)
        layers = []
        for color, shapes in boxes:
            key = tuple(shapes)
            if not key:
                continue
            if key not in self.parts:
                part = 'part'+str(len(self.parts))
                self.add(part, 0, key)
                self.parts[key] = part
            layers.append((self.parts[key], color))
        if layers:
            self.layers[name] = layers

    def compile(self, cmap, feature, family='Aftershock'):
        fb = FontBuilder(1024, isTTF=True)
        fb.setupGlyphOrder(list(self.outlines))
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(self.outlines)
        fb.setupHorizontalMetrics(self.metrics)
        fb.setupHorizontalHeader(ascent=1024, descent=0)
        fb.setupNameTable({'familyName':family,'styleName':'Regular',
                           'psName':family.replace(' ','')+'-Regular'})
        fb.setupOS2(sTypoAscender=1024,sTypoDescender=0,usWinAscent=1024,usWinDescent=0)
        fb.setupPost()
        if self.layers:
            fb.font['CPAL'] = buildCPAL([[tuple(c/255 for c in bytes.fromhex(h))+(1.0,)
                                         for h in COLORS]])
            fb.font['COLR'] = buildCOLR(self.layers,version=0,glyphMap=fb.font.getReverseGlyphMap())
        addOpenTypeFeaturesFromString(fb.font,feature)
        fb.font['head'].created = fb.font['head'].modified = 3800000000
        fb.font.recalcTimestamp = False
        return fb.font
