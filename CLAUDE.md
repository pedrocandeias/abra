# party-bench

ABRA: a foldable, origami-inspired, backless stool for parties and festivals. One
print-in-place (PIP) articulated assembly, printed in PETG with a 0.8 mm nozzle, plus
four natural wood legs. Reference printer: Bambu Lab A1 (256 × 256 × 256 mm).

- `ARCHITECTURE.md`: requirements, the mechanism concept, dimensions, print strategy,
  repo layout. Read it before changing geometry.
- `TODO.md`: milestones and next steps.

The project is public under CC BY 4.0 (`LICENSE`). `VERSION` holds the version shown in
the page footer; raise it when a change is worth telling apart (a new print file, a
mechanism change) and rerun `pagina/gerar.py`. Pushing `main` publishes the page
(GitHub Pages, https://pedrocandeias.github.io/abra/).

## Status

Printable model in `cad/`: real hinges with captive pins, leg sockets, hand slots,
feet, a wing-to-trestle coupling (`cpl_on`), a lock for the folded trestles
(`lock_on`), print files and a hinge coupon. Wing latches
and detents are not modelled, and
only `bench_mini` has been printed (2027-01-01: hinges free; faults listed in
`TODO.md`; the model changes made for them are unprinted), so clearances are
uncalibrated. `cad/params.scad` is the
source of truth for dimensions; keep `ARCHITECTURE.md` in step with it.

## Tooling

OpenSCAD is the CAD tool (`openscad`, version 2026.04). Units are millimetres and
degrees.

```
python3 scripts/check.py                                    # run after every geometry change
python3 scripts/render_hq.py [stills|anim|all] [--draft]    # Blender renders, docs/renders/, ~25 min
scripts/render.sh stills                                    # quick OpenSCAD previews, same names
python3 scripts/render_mech.py [--draft] [--test]            # section views of the mechanism, ~25 min
python3 scripts/fem.py                                      # FEM estimate, ~2 min, out/fem/
python3 scripts/fem_plots.py                                # stress maps of that run, docs/fem/
python3 scripts/drawing.py [--keep]                         # technical drawing, 4 A3 sheets, docs/drawing/*.pdf
python3 scripts/get_human_assets.py && blender -b -P scripts/make_human.py   # once: the human figure of the person stills (MakeHuman, CC0), out/assets/
python3 scripts/get_scene_assets.py                         # once: the photo and HDRI for the next one, into out/assets/
python3 scripts/render_scene.py [--draft]                   # the stool in a real photograph, docs/renders/scene_*.jpg
python3 pagina/gerar.py                                     # project page: index.html, en.html
openscad -o out/open.png -D 'pose="open"' cad/assembly.scad # preview a pose
openscad -o out/bench_print.stl  cad/print/bench_print.scad # the stool, print pose
openscad -o out/coupon_hinge.stl cad/print/coupon_hinge.scad
openscad -o out/bench_mini.stl   cad/print/bench_mini.scad  # half scale, 0.4 mm nozzle, to try the mechanism
openscad -o out/foot.stl         cad/print/foot.scad        # print four
```

`pose` is `"open"`, `"closed"`, `"print"`, or a number from 0 (closed) to 1 (open).
Add `--backend=manifold` for speed. Any parameter can be overridden with
`-D name=value`, for example `-D hinge_clear_r=0.4` on the coupon. Renders in
`docs/renders/` are generated; rerun the script rather than editing them.

`out/` holds generated files and is not committed.

The project page (`index.html`, `en.html`) is generated from `pagina/modelo.html`
and `pagina/textos.*.json`; edit those and rerun `pagina/gerar.py`. Its sizes are
copied from `ARCHITECTURE.md` and must follow it, and so are the simulation figures
in its "simulation" section, whose stress maps (`docs/fem/`) come from
`python3 scripts/fem_plots.py` after `scripts/fem.py`. Its two
typefaces are served from `docs/fonts/`; the page makes no outside requests.

## Rules for geometry work

1. **No literal dimensions in parts.** Every dimension and clearance lives in
   `cad/params.scad`. Clearances (`hinge_clear_r`, `hinge_clear_ax`, `thrust_ax`, `socket_clear`)
   must stay user-adjustable.
2. **Design to the nozzle.** Wall thicknesses are whole multiples of the extrusion
   width `ew` (0.9), axial features whole multiples of the layer height `lh` (0.4).
   Minimum wall 2 × `ew`, minimum detail 2 mm.
3. **No supports anywhere.** Overhangs stay at or under 45°; every printed body
   must start on the bed in the print pose. A knuckle that starts above the bed gets
   a 45° underside growing out of its own body (`lib/hinge.scad`). The only bridges
   allowed are the socket roofs, plus the arched crown of the two hand slots. `check.py` reports any other unsupported surface.
4. **One print.** Seat, hinges and mechanism are a single print with captive pins.
   The only post-print assembly is fitting the wood legs.
5. **One model, many poses.** Open, closed, print and intermediate views all come
   from `cad/assembly.scad` with a different `pose`. Never model a view separately.
6. **All rotation axes stay parallel to the spine** unless `ARCHITECTURE.md` is
   changed first. This is what lets the assembly print as a vertical extrusion.
7. **Loads go into hard stops, in the layer plane.** A latch or detent holds
   position; it never carries seat load. A stop only works if the joint is at the
   end of its travel when open and load pushes it further that way; check this for
   any new joint.
8. **The print must fit the Bambu Lab A1** (256 × 256 × 256 mm) in the print pose,
   with margin. The seat is a D shape, 320 wide × 245 deep, with the straight front
   edge on the bed; that shape is decided. Keep the
   required build volume stated in `ARCHITECTURE.md` current.
9. **No sharp 90° corners unless one is needed.** Sections go through `round2d`
   (`sec_rv`, `sec_rc`); give new features a radius. Faces that bear on each other
   stay flat. An edge that starts on the bed cannot take a true fillet without
   support; ask before rounding one.

## Checking work

After a geometry change, before calling it done:

- Render open, closed and print poses and look at the images.
- Run `python3 scripts/check.py`: every pose clear, the print fitting the bed, five
  separate bodies on the bed, and no unsupported surface beyond the socket roofs.
- Update the measured sizes in `ARCHITECTURE.md` if they changed.
- A clearance or hinge change needs the coupon re-exported too.

Strength, stability and durability are verified by printing and testing, not by
argument. Record what was actually printed and measured; do not write a result into
the docs that has not been observed.

## Conventions

- Frame: Y along the spine (sitter faces −Y, toward the straight edge), X across the
  seat, Z up. T1 and T2 each carry two legs; folded, the four hang parallel in one row
  under the pin, alternating T1, T2, T1, T2 from the front. In the print
  pose, model Y is printer Z.
- Body names: C (chassis), W1, W2 (wings), T1, T2 (trestles). Axes: A0 (trestle
  pin), A1, A2 (wing pins). Seat top is Z = 0.
- Docs and code comments in English. The original brief was written in Portuguese;
  its requirements are captured as R1–R14 in `ARCHITECTURE.md`.
- When a decision changes the concept, update `ARCHITECTURE.md` in the same change
  and tick or add items in `TODO.md`.
