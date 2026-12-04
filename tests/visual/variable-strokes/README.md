# Prototype: a minimum stroke thickness that changes with weight

Prototype fonts for a test on Windows. They are not release fonts. `make.py`
made them from the fonts of commit `bf9affac1`.

CAUTION: THESE FONTS HAVE THE SAME NAMES AS THE BUILT FONTS. REMOVE THE BUILT
FONTS FROM WINDOWS BEFORE YOU INSTALL THEM, AND RESTART WINDOWS.

Below weight 300, a horizontal stroke thinner than one pixel keeps its natural
thickness. The minimum thickness is 0.875 pixel at weight 100 (`LOSS = 8`).
It increases to one pixel at weight 299. Strokes of one pixel or more keep
the FontLab rounding. From weight 300, the fonts are identical to the built
fonts in FreeType and on Windows. The OpenType Sanitizer accepts the four
fonts. `tests/test_variable_strokes.py` examines the minimum and the
FreeType ink.

The first version had a minimum of 0.75 pixel at weight 100 (`LOSS = 16`).
On Windows, it made the step from 200 to 300 too large (see below).

## Windows results

`tools/windows/render.cs` made `windows/*.png` on 2026-12-04, on Windows 11
(build 26200.9974). The control is the images in `tests/visual/windows`.

- Only weights 100 and 200 change. Weights 300-900 are identical to the
  built fonts in all modes.
- In the five smoothed modes, the ink increases with weight at 9-14 px. In GDI
  monochrome it does not at some sizes, as with the built fonts.
- At 9 px, weights 100 and 200 stay pale in GDI grayscale, as with the built
  fonts.

Mean ink of LatoVar upright at 12 px (built fonts, `LOSS = 16`, `LOSS = 8`):

| Mode | 100 | 200 | 300 | 400 |
|---|---|---|---|---|
| GDI grayscale | 7.6, 4.9, 5.6 | 8.3, 6.1, 8.1 | 10.5 | 16.4 |
| DirectWrite natural symmetric | 9.4, 7.5, 8.1 | 11.0, 9.6, 10.7 | 13.7 | 19.8 |
| GDI ClearType | 12.4, 12.3, 12.3 | 13.4, 13.3, 13.3 | 15.7 | 21.9 |

Steps in GDI grayscale, from 100 to 200, 200 to 300 and 300 to 400:

| Fonts | 100 to 200 | 200 to 300 | 300 to 400 |
|---|---|---|---|
| Built fonts | +9% | +27% | +56% |
| `tests/visual/thin-strokes` | +14% | +36% | +116% |
| `LOSS = 16` | +24% | +72% | +56% |
| `LOSS = 8` | +45% | +30% | +56% |

With `LOSS = 16`, weight 200 was pale and gray, and weight 300 was sharp and
black. With `LOSS = 8`, weight 200 is close to the built fonts. The largest
step is again the step from 300 to 400, which is a decision about the
masters or the `avar` map.

GDI shows only the named instances (100, 200, 300 …). For the weights
between them, Edge (headless, DirectWrite) rendered weights 100, 150, 200,
225, 250, 275, 299, 300, 350 and 400 at 9, 12 and 16 px: `edge/*.png`
(`-build` is the built fonts, `-loss16` is the first version). In Edge, the
three fonts have almost the same ink (at most 0.2 difference), the ink
increases with weight, and weights 299 and 300 have almost the same ink
(24.5 and 24.6 at 16 px, as in the built fonts).

## FreeType results

`freetype/*.png` has the same layout as the Windows images: FreeType 2.13.2,
hinted, grayscale. `*-build.png` is the built fonts. In all four fonts, the
ink increases with weight from 100 to 450 (step 10, and 299) at 9, 12, 16,
20, 28 and 40 px. From weight 299, the ink is the same as in the built
fonts. The one drop (LatoVarLite upright, 9 px, 400 to 410) is also in the
built fonts.

FreeType ink of LatoVar upright at 12 px, in thousands (built fonts,
`LOSS = 16`, `LOSS = 8`): 109, 89, 100 (weight 100); 132, 120, 127 (200);
150, 145, 147 (250); 167 (299).

## Android results

Android API 35, on macOS, on 2026-12-04. Lines: weights 100, 200, 280, 298,
300, 340, 400 and 700. Android ink, upright, in thousands (built fonts,
`LOSS = 16`, `LOSS = 8`):

| Size | 100 | 200 | 280 | 300 |
|---|---|---|---|---|
| 12 px | 68, 52, 60 | 83, 74, 79 | 104, 102, 104 | 109 |
| 16 px | 98, 76, 87 | 126, 113, 120 | 164, 162, 164 | 173 |
| 28 px | 204, 164, 182 | 303, 280, 291 | 433, 432, 434 | 465 |

With `LOSS = 8`, the ink increases with weight in the four fonts at 9, 12,
16, 20, 28 and 40 px (48 of 48 lines). Lines from weight 300 are identical to
the built fonts.

## Other checks on macOS

- `make.py` makes the committed fonts again. Only the `head` table changes.
- The full test suite passes: 890 passed, 3 skipped.
