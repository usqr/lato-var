# Prototype: thinner horizontal strokes below weight 350

Prototype fonts for a test on Windows. They are not release fonts. `make.py`
made them from the fonts of commit `bf9affac1`. Windows: no test yet.

CAUTION: THESE FONTS HAVE THE SAME NAMES AS THE BUILT FONTS. REMOVE THE BUILT
FONTS FROM WINDOWS BEFORE YOU INSTALL THEM, AND RESTART WINDOWS.

Below weight 350, the strokes keep their natural thickness, with a minimum of
0.75 pixel (the built fonts: whole pixels). Android ink, upright, 12 px, in
thousands: weights 100, 200 and 300 go from 68, 83 and 109 to 51, 67 and 94.
The ink increases with weight at 9-40 px. Lines from weight 360 are identical.

`android/`: Android API 35 renders, with the built fonts as `*-build.png`.
Lines: weights 100, 200, 300, 340, 360, 400, 700, 900.
