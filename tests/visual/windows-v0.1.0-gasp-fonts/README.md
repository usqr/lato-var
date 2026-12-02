# v0.1.0 fonts with the gasp fix

Temporary files for a Windows comparison. Do not merge this branch.

These are the TTF files of the v0.1.0 release with `finalize.add_gasp_gray`
(`gasp` {16: 5} becomes {16: 7}). Compared with the fonts in
`build/LatoVar/fonts/`, only the x hints differ (1574 upright and 1224 italic
glyphs), and the checksum and date in `head`. The outlines, `gvar`, `cvt`,
`fpgm` and `prep` are identical.

The family names are the same as those of the fonts in `build/LatoVar/fonts/`.
Remove those fonts from Windows before you install these.
