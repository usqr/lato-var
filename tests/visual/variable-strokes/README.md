# Prototype: a minimum stroke thickness that changes with weight

Prototype fonts for a test on Windows. They are not release fonts. `make.py`
made them from the fonts of commit `bf9affac1`.

CAUTION: THESE FONTS HAVE THE SAME NAMES AS THE BUILT FONTS. REMOVE THE BUILT
FONTS FROM WINDOWS BEFORE YOU INSTALL THEM, AND RESTART WINDOWS.

Below weight 300, a horizontal stroke thinner than one pixel keeps its natural
thickness. The minimum thickness is 0.75 pixel at weight 100. It increases to
one pixel at weight 299. Strokes of one pixel or more keep the FontLab
rounding. From weight 300, the fonts are identical to the built fonts in
FreeType and on Android.

Android ink, upright, in thousands (built fonts to this prototype):

| Size | 100 | 200 | 280 | 300 |
|---|---|---|---|---|
| 12 px | 68 to 52 | 83 to 74 | 104 to 102 | 109 |
| 16 px | 98 to 76 | 126 to 113 | 164 to 162 | 173 |
| 28 px | 204 to 164 | 303 to 280 | 433 to 432 | 465 |

On Android, the ink increases with weight in the four fonts at 9, 12, 16, 20,
28 and 40 px. The OpenType Sanitizer accepts the four fonts.

## Windows results

No test yet. Compare weights 100-300 with `tests/visual/thin-strokes/windows`.
Make sure that weights 300 and more are identical to the built fonts.
