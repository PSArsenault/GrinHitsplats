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

def write_layers(style, silhouette, crit_inset=7):
    outer = silhouette.filter(ImageFilter.MaxFilter(3))
    inset = silhouette.filter(ImageFilter.MinFilter(crit_inset))
    for layer, alpha in [('Fill', silhouette), ('CritFill', inset), ('Border', outer)]:
        img = Image.new('RGBA', alpha.size, 'white')
        if layer != 'Border':
            # Two narrow pixel bands follow the silhouette. Light comes from the upper left.
            core = alpha.filter(ImageFilter.MinFilter(11))
            mid = alpha.filter(ImageFilter.MinFilter(5))
            for y in range(alpha.height):
                for x in range(alpha.width):
                    if not alpha.getpixel((x, y)) or core.getpixel((x, y)):
                        continue
                    shadow = x+4 >= alpha.width or y+4 >= alpha.height or not alpha.getpixel((x+4, y+4))
                    tone = (148 if shadow else 193) if mid.getpixel((x, y)) else (88 if shadow else 135)
                    img.putpixel((x, y), (tone, tone, tone, 255))
        img.putalpha(alpha)
        img.save(root / 'GrinHits' / (style + layer + '.tga'))


write_layers('Splat', mask)

# Chamfered ends and a wide horizontal arm leave room for four-digit heals.
heal = Image.new('L', (64, 64), 0)
ImageDraw.Draw(heal).polygon([
    (23, 3), (40, 3), (43, 6), (43, 19), (58, 19), (61, 22),
    (61, 41), (58, 44), (43, 44), (43, 57), (40, 60), (23, 60),
    (20, 57), (20, 44), (5, 44), (2, 41), (2, 22), (5, 19),
    (20, 19), (20, 6),
], fill=255)
write_layers('Heal', heal)

# Keep a wide band behind all four digits. The rays taper outside that band.
spark = Image.new('L', (64, 64), 0)
ImageDraw.Draw(spark).polygon([
    (30, 2), (33, 2), (38, 12), (42, 16), (53, 17), (57, 19),
    (58, 25), (62, 30), (62, 33), (58, 38), (57, 44), (53, 46),
    (42, 47), (38, 51), (33, 61), (30, 61), (25, 51), (21, 47),
    (10, 46), (6, 44), (5, 38), (1, 33), (1, 30), (5, 25),
    (6, 19), (10, 17), (21, 16), (25, 12),
], fill=255)
write_layers('Spark', spark, crit_inset=5)

heart = Image.new('L', (64, 64), 0)
ImageDraw.Draw(heart).polygon([
    (2, 17), (6, 10), (12, 6), (21, 6), (27, 9), (31, 14),
    (32, 14), (36, 9), (42, 6), (51, 6), (57, 10), (61, 17),
    (61, 30), (57, 38), (50, 45), (38, 54), (33, 59), (30, 59),
    (25, 54), (13, 45), (6, 38), (2, 30),
], fill=255)
write_layers('Heart', heart)
