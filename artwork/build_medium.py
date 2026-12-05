"""Build intermediate outlines from the original thin and thick fill masks."""
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

assets = Path(__file__).resolve().parent.parent / "GrinHits"
for path in assets.glob("*CritFill.tga"):
    style = path.name[:-len("CritFill.tga")]
    fill = Image.open(assets / (style + "Fill.tga")).convert("RGBA")
    thin = fill.getchannel("A")
    thick = Image.open(path).convert("RGBA").getchannel("A")
    midpoint = (sum(thin.getdata()) + sum(thick.getdata())) / 2
    candidates = [ImageChops.lighter(thick, thin.filter(ImageFilter.MinFilter(size))) for size in (3, 5)]
    fill.putalpha(min(candidates, key=lambda mask: abs(sum(mask.getdata()) - midpoint)))
    fill.save(assets / (style + "MediumFill.tga"))
