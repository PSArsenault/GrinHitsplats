# Artwork sources

The Shaded silhouette is drawn from a polygon with directional edge shading. The Original silhouette uses the eleven band widths from the first build. Starburst and Round use the addon's archived 0.4.4 and 0.4.11 silhouettes, respectively. The two TGA files here are the input masks from those development archives.

Run `python artwork/build_sprites.py` and `python artwork/build_legacy_styles.py` with Pillow installed to regenerate the 12 runtime textures. The first-beta review reproduced all 12 pixel for pixel.

The active numeric font is assembled from digit grids by `python artwork/build_font.py` using fontTools. In the first-beta check its glyph outlines, character mapping, and metrics matched the shipped fine font. The older bundled font matches the copy in the 0.4.2 development archive.

The project avatar uses GrinHitsplats' Shaded artwork and its numeric font. The gallery contains crops from the author's WoW screenshots.
