"""Adapt our archived silhouettes to the current sprite size and crit padding."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

root = Path(__file__).resolve().parent
out = root.parent / 'GrinHits'

def export(name, fill):
    mask = fill.getchannel('A')
    white = Image.new('RGBA', mask.size, 'white')
    white.putalpha(mask.filter(ImageFilter.MaxFilter(3)))
    white.save(out / (name + 'Border.tga'))
    fill.save(out / (name + 'Fill.tga'))
    fill.putalpha(mask.filter(ImageFilter.MinFilter(7)))
    fill.save(out / (name + 'CritFill.tga'))

# The first release used eleven horizontal strips with three levels of shading.
classic = Image.new('RGBA', (44,44))
draw = ImageDraw.Draw(classic)
for row, width in enumerate([8,16,28,36,32,40,32,36,28,16,8]):
    x = (44-width)//2
    tone = 255 if row < 3 else 213 if row < 8 else 160
    draw.rectangle((x,row*4,x+width-1,row*4+3), fill=(tone,tone,tone,255))

def fit(name, image):
    image = image.crop(image.getchannel('A').getbbox())
    image.thumbnail((60,60))
    ratio = 60/max(image.size)
    image = image.resize(tuple(round(n*ratio) for n in image.size),Image.Resampling.NEAREST)
    canvas = Image.new('RGBA',(64,64))
    canvas.paste(image,((64-image.width)//2,(64-image.height)//2))
    export(name,canvas)

fit('Classic',classic)
for name,version in [('Star','0.4.4'),('Round','0.4.11')]:
    fit(name,Image.open(root / (name+'-'+version+'.tga')).convert('RGBA'))
