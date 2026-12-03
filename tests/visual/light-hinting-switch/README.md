# Prototype: no hinting below weight 350

Prototype fonts for a test on Windows. They are not release fonts. `make.py`
made them from the fonts of commit `bf9affac1` in `build/LatoVar/fonts/`.

CAUTION: THESE FONTS HAVE THE SAME NAMES AS THE BUILT FONTS. REMOVE THE BUILT
FONTS FROM WINDOWS BEFORE YOU INSTALL THEM, AND RESTART WINDOWS.

A `cvt` value changes with `wght` (`cvar`). If it is negative, `prep` disables
the glyph programs with `INSTCTRL`. Only `cvt `, `cvar`, `prep` and `head`
differ from the built fonts.

- FreeType v35 and v40: at weights 100, 200, 300 and 340 the glyphs are
  identical to unhinted glyphs. At weights 360, 400 and 700 they do not change.
- Android (API 35): the light text is more even, but paler. At weight 100 and
  12 px it is almost invisible.
- Windows: no test yet.
