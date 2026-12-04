"""Build original 5x7 numeric glyphs; no third-party font or game assets."""
from pathlib import Path
root = Path(__file__).resolve().parent.parent
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

patterns = {
'0': ['01110','10001','10001','10001','10001','10001','01110'],
'1': ['00100','01100','00100','00100','00100','00100','01110'],
'2': ['01110','10001','00001','00010','00100','01000','11111'],
'3': ['11110','00001','00001','01110','00001','00001','11110'],
'4': ['00010','00110','01010','10010','11111','00010','00010'],
'5': ['11111','10000','10000','11110','00001','00001','11110'],
'6': ['01110','10000','10000','11110','10001','10001','01110'],
'7': ['11111','00001','00010','00100','01000','01000','01000'],
'8': ['01110','10001','10001','01110','10001','10001','01110'],
'9': ['01110','10001','10001','01111','00001','00001','01110'],
}
fb = FontBuilder(1000, isTTF=True)
names = ['.notdef','space'] + ['digit'+x for x in patterns]
fb.setupGlyphOrder(names)
fb.setupCharacterMap({32:'space', **{ord(x):'digit'+x for x in patterns}})
glyphs = {}
for name in names:
    pen = TTGlyphPen(None)
    rows = patterns.get(name.replace('digit',''), [])
    for y,row in enumerate(rows):
        for x,cell in enumerate(row):
            if cell == '1':
                left,bottom=x*100,(6-y)*100
                pen.moveTo((left,bottom)); pen.lineTo((left,bottom+100))
                pen.lineTo((left+100,bottom+100)); pen.lineTo((left+100,bottom)); pen.closePath()
    glyphs[name] = pen.glyph()
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics({name:(600,0) for name in names})
fb.setupHorizontalHeader(ascent=800, descent=-200)
fb.setupNameTable({'familyName':'Grin Pixel Numbers','styleName':'Regular',
 'uniqueFontIdentifier':'GrinPixelNumbers-2','fullName':'Grin Pixel Numbers',
 'psName':'GrinPixelNumbers','version':'Version 2.0'})
fb.setupOS2(sTypoAscender=800,sTypoDescender=-200,usWinAscent=800,usWinDescent=200)
fb.setupPost(); fb.setupMaxp()
fb.save(root/'GrinHits'/'GrinPixelNumbersFine.ttf')
