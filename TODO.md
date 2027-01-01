# TODO

Milestones run in order. Each one ends with something to look at or hold.
Requirement IDs (R1–R14) refer to `ARCHITECTURE.md`.

## M0: Decisions before modelling

- [x] Seat shape: D shape, Ø320 arc with a straight front edge, 320 × 245 mm.
- [x] Three legs instead of four: two folding front legs, one fixed rear leg.
      Superseded: four parallel legs, two on each trestle, folding into one row
      on the centre plane (T1 and T2 alternate along it).
- [x] Saddle scoops in the seat top.
- [x] Printer and material: Bambu Lab A1, PETG, 0.8 mm hotend. Seat depth 245 mm.
- [ ] Confirm the A1's usable build volume against the machine's own spec.
- [x] Wood stock: round rod, Ø30 × 2400 mm.
- [ ] Measure the rod's true diameter and roundness with calipers; note the species.
- [ ] Set the design load (proposed: 100 kg user, static test at 1.5×).

## M1: Kinematic skeleton

- [x] `cad/params.scad` as the single source of dimensions.
- [x] Section profiles of C, W1, W2, T1, T2 on axes A0, A1, A2.
- [x] `cad/assembly.scad` with `pose` = open, closed, print, and a 0..1 sweep.
- [x] `scripts/check.py`: collisions at twelve poses, sizes, bed fit. All clear.
- [x] Stops verified: bodies overlap as soon as a joint goes past 0°, 90° or the splay angle.
- [x] Concept corrected: wings fold up against a fixed chassis (v0 could not be
      held by rigid stops).
- [x] Closed size and feet measured; `ARCHITECTURE.md` updated.
- [x] Feet: four identical caps with angled soles (`cad/print/foot.scad`).
- [x] Renders and open/close animation (`scripts/render.sh`, `docs/renders/`).
- [ ] Decide whether a 600 mm long closed pack is acceptable.
- [ ] Tune `leg_splay` and `leg_cant` against tipping margins.

## M2: Hinge and test coupons (R5)

- [x] `lib/hinge.scad`: stations along the axis, knuckles with 45° undersides,
      captive pins, parametric radial and axial clearance.
- [x] `print/coupon_hinge.scad`: bottom 80 mm of the spine with all three hinges.
- [x] Print `bench_mini.stl` (half scale, 0.4 mm nozzle) and try the mechanism.
      Printed 2027-01-01 (white, no legs fitted). Observed by the author:
      - the five bodies printed in place and all three hinges came free; wings and
        carriers fold and open;
      - opening the wings does not bring the carriers fully to their stops: they
        only settle when weight is put on the seat;
      - closed, held by the hand slots and shaken, the carriers swing: nothing
        locks them when folded;
      - the parts slide slightly against each other (horizontally, as reported;
        direction to be confirmed).
      Confirmed later: the sliding is along the spine.
- [x] Model changes for the three faults (2027-01-01, not printed): the lever wall
      follows the coupling finger at `cpl_gap` 0.2 instead of 0.5; a tooth on each
      wing and a fin on each trestle lock the carriers when folded (`lock_on`); one
      thrust knuckle per body with a one-layer gap (`thrust_ax`).
- [ ] Print `bench_mini` again and record, for each of the three: do the carriers
      reach their stops without load, do they stay put when folded and shaken, is
      the sliding gone, and did the thrust knuckles come free.
- [ ] If the carriers still stop short: a sprung lever that pushes past the stop.
- [ ] Print the coupon in PETG on the A1 at 0.3, 0.4, 0.5, 0.6 mm radial clearance
      (`-D hinge_clear_r=...`); record which free cleanly and how they feel.
- [ ] Socket coupon for the real rod, with the screw hole.
- [ ] Write the calibrated values back into `params.scad`.

## M3: Full print model

- [x] Knuckle layout along A0 (C, T1, T2) and along A1, A2 (C, wing).
- [x] Trestle bosses filled in at 45°, flat-topped teardrop socket bores, screw holes.
- [x] Hand slots through the wings (R12).
- [x] Chamfered seat top edges.
- [x] `print/bench_print.scad`; checks for body count, bed contact and overhangs.
- [x] Wider trestle stop face (flange) to cut the stop force.
- [x] Reinforce against side loads on the feet: box spine, rear flanges, arc key
      between flange and trestle (see Simulation in ARCHITECTURE.md).
- [x] Rear socket removed with the move to four legs.
- [x] Wing pins reached a simulated limit at about 80 kg: pin Ø10, knuckle Ø17,
      axis 9 mm down, rib 14.5 mm deep. Rerun: about 155 kg; the wing rim now
      governs at about 130 kg.
- [x] Couple the trestles to the wings: a finger under each wing pushes a lever on
      its trestle over the last 20° (opens only; the legs close by gravity).
- [ ] Print the coupon and judge the coupling: clearances, and whether the 4.5 mm
      finger survives a push on a foot.
- [ ] Sit test for the footprint: skewed 55 mm, and only 110 mm deep on the centre
      line (Y = 52 to 162). Check tipping backward first.
- [ ] Wing latches with thumb release; trestle detents (R10), and a coupon for them.
- [x] Round the corners of every section; half-round slot ends; trestle plate and
      rear boss shoulders.
- [ ] Round the edges that run across the print: flange and trestle ends, boss rims,
      underside of the seat rim (R9).
- [ ] Add a minimum-wall check against `ew`.
- [ ] Slice in Bambu Studio with the A1 0.8 mm PETG profile: confirm no supports are
      generated, choose walls and infill, record print time and mass.

## M4: Prototype

- [ ] Print the stool. Note time, filament mass, any warping at the wing tops.
- [ ] Free the hinges; note what stuck.
- [ ] Cut four legs to `leg_len`, square; fit and screw. Print and fit four feet;
      check the push fit and whether they need TPU or a screw.
- [ ] Open/close cycles: time it, check the latch, detents and pinch points.
- [ ] Static load test in steps up to the design load; then off-centre and tipping.
- [ ] Sit test for the 245 mm seat depth.
- [ ] Log results and feed changes back into params and architecture.

## M5: Design board (R14)

- [ ] Open perspective.
- [ ] Closed perspective with dimensions from the model.
- [ ] Opening sequence, 3–4 steps, from the pose sweep.
- [ ] Print posture on the A1 bed, with the required build volume.
- [ ] Section through the PIP hinge showing the captive pin and clearances.
- [ ] Details: lock, and wood leg fixing.
- [ ] Assemble into one board; matte single-colour print and visible wood (R13).

## Later

- [ ] Positive latches on the trestles if detents prove too weak.
- [ ] 210 mm seat depth variant for 220 mm Z printers.
