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

`tools/windows/render.cs` made `windows/*.png` on 2026-12-04, on Windows 11
(build 26200.9974). The control is the images in `tests/visual/windows`.

- Only weights 100 and 200 change. Weights 300-900 are identical to the
  built fonts in all modes.
- Weight 100 is identical to `tests/visual/thin-strokes/windows`.
- In the five smoothed modes, the ink increases with weight at 9-14 px. In GDI
  monochrome it does not at some sizes, as with the built fonts.

Mean ink of LatoVar upright at 12 px (built fonts to this prototype):

| Mode | 100 | 200 | 300 | 400 |
|---|---|---|---|---|
| GDI grayscale | 7.6 to 4.9 | 8.3 to 6.1 | 10.5 | 16.4 |
| DirectWrite natural symmetric | 9.4 to 7.5 | 11.0 to 9.6 | 13.7 | 19.8 |
| GDI ClearType | 12.4 to 12.3 | 13.4 to 13.3 | 15.7 | 21.9 |

The step from 300 to 400 is again as in the built fonts (+56% in GDI
grayscale). But the step from 200 to 300 in GDI grayscale is now +72% (built
fonts: +27%). Weight 200 is pale and gray, and weight 300 is sharp and black.

## FreeType results

`freetype/*.png` has the same layout as the Windows images: FreeType 2.13.2,
hinted, grayscale. `*-build.png` is the built fonts. In all four fonts, the
ink increases with weight from 100 to 450 (step 10, and 299) at 9, 12, 16,
20, 28 and 40 px. From weight 299, the ink is the same as in the built
fonts. The one drop (LatoVarLite upright, 9 px, 400 to 410) is also in the
built fonts.
