![ABRA](docs/logo/abra.svg)

# ABRA: a folding stool, printed in one piece

ABRA is a portable, backless stool for parties, festivals and outdoor events. The
seat, its hinges and the leg mechanism are a single print-in-place assembly in PETG;
four round wooden legs are the only parts added afterwards. Folded, it lies flat.

- Project page: <https://pedrocandeias.github.io/abra/> (Portuguese and English)
- Technical drawing: [Portuguese](docs/drawing/abra-desenho-tecnico.pdf),
  [English](docs/drawing/abra-technical-drawing.pdf)
- Design notes, dimensions and print strategy: [ARCHITECTURE.md](ARCHITECTURE.md)
- What is done and what is next: [TODO.md](TODO.md)

**Status: in development.** Only a half-scale test of the mechanism has been printed.
The full-size stool has not been printed or load tested; do not sit on one before it
has been.

## Build it

The model is OpenSCAD (2026.04 or later); every dimension and clearance is in
`cad/params.scad`.

```
openscad -o out/coupon_hinge.stl cad/print/coupon_hinge.scad   # hinge test piece, print first
openscad -o out/bench_mini.stl   cad/print/bench_mini.scad     # half scale, 0.4 mm nozzle
openscad -o out/bench_print.stl  cad/print/bench_print.scad    # the stool, 0.8 mm nozzle
openscad -o out/foot.stl         cad/print/foot.scad           # print four
```

## Version

The current version is in [VERSION](VERSION) and is shown in the footer of the project
page. Versions below 1.0 are prototypes: dimensions and clearances may change.

## Licence

© 2026–2027 Pedro Candeias. The whole project (model, drawings, images, page and
texts) is under the [Creative Commons Attribution 4.0 International licence
(CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/): you may use, adapt and
share it, commercially too, as long as you credit the author, link to the licence and
say whether you made changes. Full text in [LICENSE](LICENSE).

Suggested attribution: "ABRA, folding stool by Pedro Candeias, CC BY 4.0,
https://github.com/pedrocandeias/abra".

Not covered by that licence: the two typefaces in `docs/fonts/` (SIL Open Font
License 1.1, see the README there). The park photograph and its lighting ("Autumn
Park" by Sergej Majboroda, Poly Haven) and the MakeHuman assets behind the human
figure are CC0.
