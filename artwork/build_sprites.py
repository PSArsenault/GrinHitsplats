"""Original pixel art masks, authored offline; no game or third-party artwork."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
root=Path(__file__).resolve().parent.parent
mask=Image.new('L',(64,64),0)
# Distinct edges around a broad centre keep the shape legible at 26 px.
points=[
    (10,10),(17,11),(15,3),(25,8),(32,9),(38,1),(40,8),(49,6),
    (53,11),(56,16),(61,13),(57,24),(56,30),(62,36),(56,37),(57,47),
    (51,49),(54,57),(44,54),(39,55),(35,62),(31,55),(21,56),(17,60),(16,53),
    (8,52),(10,44),(2,46),(7,36),(6,30),(1,25),(8,24),(6,17),
]
ImageDraw.Draw(mask).polygon(points,fill=255)
outer=mask.filter(ImageFilter.MaxFilter(3))
crit_fill=mask.filter(ImageFilter.MinFilter(7))
for name,alpha in [('SplatFill',mask),('SplatCritFill',crit_fill),('SplatBorder',outer)]:
    img=Image.new('RGBA',(64,64),'white')
    if name!='SplatBorder':
        # Two narrow pixel bands follow the silhouette. Light comes from the upper left.
        core=alpha.filter(ImageFilter.MinFilter(11))
        mid=alpha.filter(ImageFilter.MinFilter(5))
        for y in range(64):
            for x in range(64):
                if not alpha.getpixel((x,y)) or core.getpixel((x,y)):
                    continue
                shadow=x+4>=64 or y+4>=64 or not alpha.getpixel((x+4,y+4))
                tone=(148 if shadow else 193) if mid.getpixel((x,y)) else (88 if shadow else 135)
                img.putpixel((x,y),(tone,tone,tone,255))
    img.putalpha(alpha)
    img.save(root/'GrinHits'/(name+'.tga'))
