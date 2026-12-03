# Prototype: thinner horizontal strokes below weight 350

Prototype fonts for a test on Windows. They are not release fonts. `make.py`
made them from the fonts of commit `bf9affac1`.

CAUTION: THESE FONTS HAVE THE SAME NAMES AS THE BUILT FONTS. REMOVE THE BUILT
FONTS FROM WINDOWS BEFORE YOU INSTALL THEM, AND RESTART WINDOWS.

Below weight 350, the strokes keep their natural thickness, with a minimum of
0.75 pixel (the built fonts: whole pixels). Android ink, upright, 12 px, in
thousands: weights 100, 200 and 300 go from 68, 83 and 109 to 51, 67 and 94.
The ink increases with weight at 9-40 px. Lines from weight 360 are identical.

`android/`: Android API 35 renders, with the built fonts as `*-build.png`.
Lines: weights 100, 200, 300, 340, 360, 400, 700, 900.

## Windows results

`tools/windows/render.cs` made `windows/*.png` on 2026-12-03, on Windows 11
(build 26200.9974). The control is the fonts of `build/LatoVar/fonts`. Its
LatoVar images are identical to those in `tests/visual/windows`.

- Only weights 100, 200 and 300 change. Weights between 300 and 400 have no
  Windows test.
- In the five smoothed modes, the ink increases with weight at 9-14 px. In GDI
  monochrome it does not at some sizes, as with the built fonts.
- Four Arial images (DirectWrite ClearType) differ between Windows sessions.

Mean ink of LatoVar upright at 12 px (built fonts to this prototype):

| Mode | 100 | 200 | 300 | 400 |
|---|---|---|---|---|
| GDI grayscale | 7.6 to 4.9 | 8.3 to 5.6 | 10.5 to 7.6 | 16.4 |
| DirectWrite natural symmetric | 9.4 to 7.5 | 11.0 to 9.2 | 13.7 to 12.0 | 19.8 |
| GDI ClearType | 12.4 to 12.3 | 13.4 to 13.2 | 15.7 to 15.4 | 21.8 |

The strokes are more even, but weights 100-300 are paler and the step from 300
to 400 is larger. In FreeType, the ink goes down by at most 2% from weight 349
to 350 at 20, 28 and 40 px, in most of the fonts.
