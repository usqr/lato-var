# Windows images

`tools/windows/render.cs` made these images on 2026-12-07 from the fonts of
commit `0d5ec0334`, on Windows 11 25H2 (build 26200.9974). `gdi` is GDI and
`dw` is DirectWrite. Arial is the control. Refer to `docs/testing.md` for the
procedure.

The images are a record. They are not approved baselines, and no test compares
them.

## Comparison with commit `df26e0bd4`

Commit `23b913c03` lets thin strokes keep their natural thickness below weight
300. The images before this change came from the fonts of commit `df26e0bd4`.

Change of the mean ink, LatoVar upright:

| Size | GDI grayscale 100 | GDI grayscale 200 | DW natsym 100 | DW natsym 200 |
|---|---|---|---|---|
| 9 px | −29% | −4% | −14% | −3% |
| 10 px | −25% | −2% | −13% | −2% |
| 11 px | −7% | −2% | −12% | −2% |
| 12 px | −27% | −2% | −14% | −2% |
| 13 px | −10% | −3% | −13% | −3% |
| 14 px | −26% | −2% | −13% | −2% |

- At weights 300-900, the ink is identical in all 24 LatoVar and LatoVar Lite
  images.
- In GDI ClearType, weights 100 and 200 change by 1% or less.
- The italic loses a little less: 22-26% at weight 100 in GDI grayscale, except
  at 11 and 13 px.
- LatoVar Lite upright loses 25-30% at weight 100 in GDI grayscale at all
  sizes. LatoVar loses only 7% at 11 px and 10% at 13 px. The cause of this
  difference is not known.
- The DirectWrite gdiclassic and natsym images of Arial also changed, by 56 to
  1,281 pixels. Arial is the control, so these changes do not come from the
  fonts.
- A second run of `render.cs` used the same build and the same fonts. All 24
  LatoVar images and the 6 GDI images of Arial were identical to the first
  run. The DirectWrite gdiclassic and natsym images of Arial changed by 127 to
  4,225 pixels. Thus these Arial images change from one run to the next, and
  the Arial changes above are probably not related to the font change. The
  Arial images in this folder come from the second run.

The ink is the sum of (255 − gray value) to the right of the labels, in a band
of 20 px around each baseline.

## Earlier comparison: `df26e0bd4` with v0.1.0 plus the `gasp` fix

These fonts differ from v0.1.0 plus the `gasp` fix only in the x hints and in
`head`. The outlines and `gasp` are identical. The removal of the x hints (#4)
thus causes the differences below. `gasp` does not.

Change of the mean ink, LatoVar upright, GDI grayscale:

| Size | 100 | 200 | 300 | 400 | 900 |
|---|---|---|---|---|---|
| 9 px | −44% | −42% | −36% | −20% | +1% |
| 10 px | −46% | −41% | −33% | −14% | −13% |
| 11 px | −45% | −41% | −32% | −10% | −12% |
| 12 px | −44% | −39% | −27% | +1% | −8% |
| 14 px | −43% | −35% | −23% | +6% | 0% |

- The italic loses less: 23% at weight 100 and 13% at weight 300, at 12 px.
- In GDI ClearType, weights 400-900 are equal within 2% at all sizes from 9 to
  14 px. Upright weight 100 loses 9-11%.
- By eye, the text is paler but more even. With x hints, weights 100-300 have
  black stems next to almost invisible diagonals, and some letters become bold
  too early (for example `H` at weight 700 and 12 px).
- At 9 px in GDI grayscale, weights 100-200 are almost unreadable.
