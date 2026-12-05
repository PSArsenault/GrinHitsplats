# Artwork sources

The Shaded silhouette is drawn from a polygon with directional edge shading. The Stepped silhouette uses the eleven band widths from the first build. Starburst and Round use the addon's archived 0.4.4 and 0.4.11 silhouettes, respectively. The two TGA files here are the input masks from those development archives.

Run `python artwork/build_sprites.py` and `python artwork/build_legacy_styles.py` with Pillow installed to regenerate the 21 base textures. Then run `python artwork/build_medium.py` for the seven intermediate outline fills. The Plus, Spark and Heart healing shapes each have an original polygon and use the Shaded style’s directional edge shading.

Grin Pixel is assembled from digit grids by `python artwork/build_font.py` using fontTools. In the first-beta check its glyph outlines, character mapping, and metrics matched the shipped fine font. The older font is archived in this artwork directory. The Blizzard font choices reference assets in the game client.

The project avatar uses GrinSplats' Shaded artwork and its numeric font. The gallery contains crops from the author's WoW screenshots.
