# Windows images

`tools/windows/render.cs` made these images on 2026-12-02 from the fonts of
commit `df26e0bd4`, on Windows 11 25H2 (build 26200.9974). `gdi` is GDI and
`dw` is DirectWrite. Arial is the control. Refer to `docs/testing.md` for the
procedure.

The images are a record. They are not approved baselines, and no test compares
them. At 12 px in GDI grayscale, the upright weights 100 and 300 have less ink
than v0.1.0 with the `gasp` fix (−44% and −27%). The cause is not known.
