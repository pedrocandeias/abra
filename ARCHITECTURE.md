# Architecture

Foldable, backless, single-person stool for parties and festivals: one print-in-place
(PIP) articulated assembly plus natural wood legs. This file describes the product
architecture (mechanism, dimensions, print strategy) and the repo/CAD architecture.

Status (2026-12-30): **printable model, nothing printed yet.** `cad/params.scad` is
the source of truth for dimensions. Hinges, captive pins, leg sockets, hand slots
and print files are modelled and pass the automated checks. Latches and detents are
not modelled, bodies are solid (the slicer sets walls and infill), and clearances
are uncalibrated. Sizes marked "measured" come from `scripts/check.py`; loads and
everything about real printing are still estimates.

## 1. Requirements (from the design brief)

| ID | Requirement |
|----|-------------|
| R1 | Foldable single stool, no backrest, origami-inspired: rigid hinged seat panels whose fold lines really reduce the closed volume. |
| R2 | Seat, hinges and folding mechanism come off the printer as **one print**, already articulated, with captive pins. Post-print assembly = fitting the wood legs only. |
| R3 | Designed for FDM with a **0.8 mm nozzle**; walls, details, fits and clearances derived from extrusion width and layer height. |
| R4 | No supports inside hinges, moving fits or any inaccessible zone. Joints accessible for freeing and inspection. |
| R5 | Hinge and fit clearances are adjustable CAD parameters; a small hinge test coupon is printed first. |
| R6 | Compact print posture; required build volume stated explicitly. Reference bed 220 × 220 mm. Must be printable in PETG on a Bambu Lab A1 (256 × 256 × 256 mm) or similar. |
| R7 | Legs cut from wood stock approx. 2400 mm long × 30 mm section. Cylindrical dowel fit, socket diameter parametric. Legs retained in transport and use, replaceable. |
| R8 | Seat height 430–450 mm. Seat about 320 × 320 mm, adjustable to the mechanism. Decided: a partly circular seat, 320 wide × 245 deep. |
| R9 | Rounded seat edges; hinges placed to minimise finger pinching. |
| R10 | Defined axes, motion limits and open stops. Mechanical lock in the use position, released only by a deliberate action. |
| R11 | Bearing surfaces carry seat load into the legs. Stability, strength and durability are things to verify by prototyping, not assumed. |
| R12 | Open/close fast, tool-free, nothing removed. Handle or strap passage. Carried in one hand or strapped to a backpack. |
| R13 | Contemporary, geometric look: visible natural wood + one matte print colour. Fold lines and hinges are part of the visual language. |
| R14 | Deliverable: one design board with six views (open, closed with dimensions, 3–4 step sequence, print posture on the bed, PIP hinge section, lock and leg-fixing details), same components and proportions in every view. |

## 2. Constraints that shape the concept

Three facts fall out of the numbers and rule out most layouts:

1. **The seat cannot be printed flat.** A 320 × 320 seat is 2.1× the area of a
   220 × 220 bed, and no rigid panel dimension can exceed about 210 mm in the bed
   plane. Panels therefore print standing on edge, and one seat dimension is limited
   by the printer's Z travel, about 245 mm on the A1.
2. **Legs are about twice as long as any printable panel** (≈ 420 mm against ≤ 245 mm).
   Legs that fold flat under the seat stick out by more than their own half-length,
   and legs that all fold the same way cannot all bear on hard stops under load.
3. **Layer orientation decides strength.** Hinges, stops and seat bending should be
   loaded in the plane of the layers, not across them.

## 3. Concept v1: "Folio" with a fixed spine

Five printed bodies on three parallel axes. A narrow fixed spine (the chassis) runs
front to back. The two seat halves hinge on its edges and fold **up**, like closing
a book upwards. The stool stands on **four legs**: two leg carriers hang from a pin under the
spine and swing outward, each with two legs. Folded, the four legs hang in a single
row under the spine.
Every rotation axis is parallel to the spine, so the print is a set of 2D profiles
extruded along it, standing on end.

The seat is a **D shape**: a Ø320 circle with the front cut straight, 320 mm wide and
245 mm deep, with a straight front edge about 270 mm long. The sitter faces the
straight edge (−Y). The straight edge is what
stands on the bed. An arc starting on the bed would overhang past 45°; cut here, the
outline leaves the bed at about 32° from vertical, and the rear arc closes at the
top of the print with no overhang.

Coordinate frame (use position): **Y** along the spine (front–back, sitter faces −Y),
**X** across the seat, **Z** up, seat top at Z = 0. In the print posture model Y is
printer Z.

### Why the wings fold up

The first version (v0) had the wings folding down around the legs, each resting on
its leg carrier. That cannot work with rigid stops: body weight pushes the wing down
and the leg carrier outward, toward each other, which is also the direction they
move to close. A stop can only block motion past the end of a joint's travel, so
that layout needs a load-bearing prop or latch.

In v1 every joint is at the end of its travel when the stool is open, and load
pushes it further that way:

- a wing cannot drop below flat (it closes upward);
- a leg carrier cannot splay past 16° (it closes inward).

Both stop against the chassis. The cost is pack length: the wings stand above the
spine when closed, instead of covering the legs.

### Bodies

| Body | Qty | Description |
|------|-----|-------------|
| C (chassis) | 1 | Fixed spine, 32 mm wide at the seat, full seat depth. A top bar flush with the seat, a fold groove 9 × 9 mm each side, and two skirts hanging 34 mm below the seat top, with a flange out to X = ±32 along 236 mm. The channel between the skirts is solid down to the pin axis. Owns all three pins. |
| W1, W2 (wings) | 2 | Seat halves, each most of half the D: 144 mm wide. Wedge section, 14 mm at the root tapering to 10 mm at the tip, with a saddle scoop cut into the top. A stop rib 14.5 mm deep runs under the root, down to just above the flange, and a hand slot goes through each wing. At the bed end the rib carries the coupling finger. |
| T1, T2 (trestles) | 2 | Leg carriers, 236 mm long, on two knuckles each. A shoulder and root block at the top, a plate hanging from the shoulder, and two socket bosses that reach from the plate across the centre plane, under the pin. T1 has the first and third socket of the row, T2 the second and fourth, so the sockets are not mirrored; the shoulder and plate are. The plate is a D, straight at the front and rounded at the rear, and each boss is joined to it by a 45° wedge on both sides. |
| Legs | 4 | Ø30 wood rod, all 399 mm. Not printed. |
| Feet | 4 | Identical push-fit caps on the leg ends, printed separately. |

The five printed bodies are one print, linked by three captive pins.

### Axes, limits, stops

| Joint | Axis | Closed | Open | Open stop |
|-------|------|--------|------|-----------|
| Wing ↔ chassis | A1, A2 at X = ±16, 9 mm below the seat top | Wing vertical, pointing up, 90° | Wing flat, 0° | Wing root and stop rib butt against the outside of the skirt, below the axis. |
| Trestle ↔ chassis | A0 on X = 0, 26 mm below the seat top; T1, T2 and C share the pin | Trestle hanging, 0° | Swung outward 16° | Trestle shoulder lies flat against the underside of the flange. |

The skirt is loaded from both sides at once: the wing rib presses inward on its
outer face and the trestle shoulder presses up on its flange.

Because the wing axis is 9 mm below the surface, the part of the wing above the
axis swings inward as it folds. The grooves in the chassis make room for that, and
they are the visible fold lines. Nothing stands proud of the seat surface.

### Load path

Sitter → wings → skirts → trestle shoulders and A0 pin → sockets → legs → ground.

Rough static figures for a 100 kg user, centred. The stops are close to their
axes, so the forces are large:

- Trestle: about 58 N·m (half the load on two feet 119 mm off centre), on a stop
  face centred about 21 mm from A0 and 236 mm long. Roughly 2.7 kN on the stop and
  the same on the pin, which each trestle holds with two knuckles.
- Wing: about 25 N·m, on a stop centred about 11 mm below its axis. Roughly
  2.3 kN per wing, on five knuckles.

These are sanity checks only (R11), and they make the pins the first thing to test.
A wider flange or a deeper rib would lengthen the lever arms.

A wing cannot close under the sitter's weight. Closing means folding up, and weight
pushes down, which is the direction of the stop: the root and rib are pressed
harder against the skirt. What can fail is strength, at the wing pin, the rib or
the skirt, and the wing is only 7 mm thick under the deepest part of the saddle.

### Seat shape (R9)

Each wing has a scoop cut 5 mm into its top: deepest 82 mm from the centre line and
150 mm from the front edge, running out to nothing at the back and at the outer rim,
and still 3 mm deep at the front edge for the thighs. The scoops start 28 mm from
the centre line because the wing knuckles sit just under the surface there, so the
spine stays as a flat ridge 56 mm wide. The surface is a height field in
`parts/wing.scad`; its slopes are under 10° and print as plain walls.

### Styling

The printed part is meant to read as one soft object, not as a bracket:

- Seat rim: rounded top and bottom (4 mm each) like a pebble, round the whole arc.
  The rounding follows the tapered underside of the wings, so the rim is the full
  thickness of the seat plate everywhere; only the ribs, knuckles and spine below
  the plate are set back 4 mm. The straight front edge stands on the bed, where a
  true fillet would need support. Its edges are rounded with an arc of 6 mm radius
  that leaves the bed at 45°: on top, following the scoop, and under each wing
  outside the stop rib. That takes 1.8 mm off each side of the wings' footing on
  the bed.
- Trestles: the two plates are the same, mirrored, and a D like the seat: straight
  at the front, where they stand on the bed, and a quarter ellipse (28 × 58 mm)
  at the rear, behind the last socket. Only the sockets and the hinge knuckles
  sit at different positions on T1 and T2.
- Sockets: chamfered mouths, like ferrules. Each has a 45° wedge to its plate
  below it (the corbel it prints on) and the same wedge above it. Folded, the
  upper wedge of one socket and the corbel of the next, on the other trestle,
  nest along a diagonal seam 1.1 mm wide, so the row of sockets reads as one
  block with a zigzag joint. The two ends of the row are filled the same way:
  T2 has an upper wedge ahead of the first socket, T1 a corbel behind the last.
- Flanges end in a rounded tab, 30 mm long.
- Feet are slightly conical, wider at the sole.
- Every section has rounded outside corners and filleted inside corners.

None of this adds an unsupported surface: the curves lie either in the section,
in surfaces of revolution about an axis that is horizontal on the printer, or on
faces that point up in the print.

### Four parallel legs in one row

All four legs are parallel to each other and square to the spine, and all the same
length. Folded, they hang in a single row on the centre plane, directly under the
pin, at Y = 24, 79, 134 and 189. The last socket is 47 mm short of the rear end
so that both plates can end in the same rounded corner. They alternate between the trestles: T1 carries
the first and third, T2 the second and fourth. Each socket boss reaches from its
trestle's plate across the centre plane, and passes the other trestle's plate with
clearance. The closed pack is 71 mm thick, set by the trestle plates and the
flanges; the row of legs itself is 30 mm.

The cost is symmetry. Open, the legs splay 16° and the feet stand 119 mm either
side of the centre, but T2's feet are 55 mm further back than T1's: the footprint
is a parallelogram, 238 mm wide, with corners at Y = 24 and 134 on one side and
79 and 189 on the other. On the centre line the supported depth is 110 mm (from
Y = 52 to 162) where the earlier rectangle had 192 mm (24 to 216), and it sits
forward of the middle of the 245 mm seat. Tipping backward is the weak
direction, most of all over the T1 side, whose rear foot is at Y = 134; a sit
test has to say whether it is acceptable. Moving the sockets back again costs
the rounded end of the plates.

Because the legs hang under the pin, a lifted stool with its wings up lets the
trestles fall to exactly 0° under their own weight.

Earlier versions: three legs with a fixed rear leg leaning back in a socket under
the spine (lighter, but the legs did not fold parallel and the rear socket was
the weakest point in the simulation); then four legs in two pairs side by side,
19.5 mm either side of the centre, on a 278 × 192 mm rectangle, 77 mm thick when
closed.

### Coupling: the wings open the legs

Modelled, not printed. `cpl_on = false` removes it.

A finger under each wing, at the bed end of its stop rib, curls round the wing
hinge. Over the last 20° of the wing's travel its tip meets a lever on the
trestle, beside the hinge pin, and pushes the trestle out; when the wing reaches
flat the trestle is at exactly 16°, on its stop. Finger and lever are 7.2 mm
tall and stand on the bed. They take the place of the first chassis knuckle on
A0, and the chassis is cut away around their travel.

- It works one way. The finger opens the legs; lifting the wing only withdraws
  it. The legs then close under their own weight when the stool is lifted, or by
  hand.
- With the wings flat, the finger stands behind the lever, 3.4° short of the line
  between the two axes, so a trestle cannot fold inward without lifting its wing.
  It positions the legs; it is not a stop for seat load, which goes into the
  flange as before.
- The legs can also be opened by hand first: the lever is cut clear of the finger
  for every trestle angle beyond the one the finger imposes.
- The finger is 4.5 mm thick. A hard inward kick on a foot loads it with the
  leverage of the whole leg (about 35 to 1), which it will not survive. This needs
  a print to judge, and possibly a thicker finger.

### Simulation (not a test)

`scripts/fem.py` runs a linear static finite element estimate of a wing, a trestle and
the chassis (1.5 mm cubic elements, CalculiX). It assumes solid isotropic PETG
(E 2.1 GPa) and replaces contact with fixed supports, and it compares against
assumed strengths of 40 MPa in the layer plane, 20 MPa in tension across layers
and 15 MPa in shear between layers. None of that has been measured. Figures are
the 99.9 % stress level, which leaves out the peaks at support edges.

Run of 2026-12-31, 100 kg user, four legs in one row, Ø10 wing pins, C-shaped hand
slots, sockets 45 mm deep:

| Case | In plane | Across layers | Between layers | Deflection | Reaches a limit at |
|------|---------:|--------------:|---------------:|-----------:|-------------------:|
| Chassis, the user on both wings (wing pins and skirts loaded, flanges held) | 17.0 MPa | 12.7 | 4.3 | 1.0 mm | ≈ 155 kg |
| Wing, half the user on the scoop | 15.3 | 4.2 | 2.7 | 3.1 mm | ≈ 260 kg |
| Wing, half the user on the outer rim | 31.4 | 10.7 | 7.5 | 14.1 mm | ≈ 125 kg |
| Trestle, a quarter of the user on each leg | 4.0 | 2.0 | 1.4 | 0.3 mm | ≈ 1000 kg |
| Trestle, half the user on its rear leg alone | 7.0 | 3.4 | 2.5 | 0.5 mm | ≈ 575 kg |
| Trestle, 100 N fore–aft at each foot | 4.6 | 3.0 | 2.2 | 0.2 mm | ≈ 670 N |

Reading: the wing governs when the user sits on its outer rim, at about 125 kg
with no safety factor, and the wing pins follow at about 155 kg. An earlier run
with Ø8 pins and a stop rib 8 mm deep put the pins at about 80 kg: each wing
levered on its pin with 2.9 kN. The pins are now Ø10 in Ø17 knuckles, the axis is
9 mm below the seat, and the rib reaches down to the flange, which cuts the lever
force to about 2.3 kN. The pin is still only six or seven elements across in this
mesh, so the figure is coarse. The trestle is the T2 one, with the full D plate
and the wedges on both sides of each socket, which roughly halved its stresses
(the wedge ahead of its first socket was added after this run); its rows assume the arc
key holds the shoulder sideways, and the model fixes it there. The coupling finger
and lever are not in any load case.

Reinforcements made because of earlier runs:

- The channel between the skirts is solid down to the pin axis along the whole
  spine (the hinge is cut out of it).
- Arc key: a ridge under each flange, concentric with A0 (radius 25, 4.5 wide,
  3 deep), drops into a groove in the trestle shoulder as the trestle opens. It
  stops the trestle sliding or twisting under the flange.
- Four legs on two full-length trestles replaced the fixed rear leg, whose socket
  reached a limit at about 160 N of sideways push on its foot.
- Wing pins Ø8 → Ø10, knuckles Ø15 → Ø17, wing axis 8 → 9 mm below the seat, and
  the stop rib 8 → 14.5 mm deep.

### Lock (R10)

Load holds every joint against its stop, so the locks only hold position when the
stool is lifted or bumped. None of them carries seat load.

- **Folded lock** (`lock_on`, `parts/lock.scad`; modelled, not yet printed): the
  last knuckle of each wing, at the rear end of the spine, carries a tooth, and
  each trestle carries a fin beside it. With the wings up the tooth stands in the
  fin's way and the trestle cannot open more than about 1°. Over the last 20° of
  the wings' travel the tooth pushes the fin, and so the legs, home. With the
  wings below about 70° the trestles are free, as in the print pose. The lock is
  not self-locking: a push on the legs tries to open the wings (through a 12 mm
  arm), so it holds for as long as the wings are held together, by the hand in
  the slots today and by the wing latches later. The legs can no longer be opened
  by hand while the wings are up.

- **Wing latches**: a snap between each wing's stop rib and the skirt, engaging when
  the wing reaches flat. Released by a thumb tab. This is the deliberate action
  needed to close.
- **Trestle detents**: a snap-over ridge holds each trestle against its stop.

Neither is modelled yet. Without them the stool still stands and takes load, but
the wings and trestles swing freely when it is lifted.

### Hinges (R2, R4)

All three hinges print with their axis vertical. Each is a row of knuckles along Y,
alternating between bodies, on a pin that is part of the chassis:

- A0: Ø12 pin, Ø20 knuckles, order T1, C, T2, C, T1, C, T2, C above a foot that
  stands the pin on the bed (the coupling levers take the place of a first chassis
  knuckle).
- A1, A2: Ø10 pin, Ø17 knuckles, C and wing alternating, five wing knuckles each.

The pins are captive because a pin is one piece with the chassis knuckles above and
below every ring.

A knuckle that starts above the bed cannot begin as a ring in mid-air. Its
underside is therefore a 45° plane that grows out of its own body and closes round
the pin as it rises, so it prints as an ordinary overhang with no support and no
bridge. Its top is flat. The flat top below and the sloped underside above never
touch at any hinge angle. The cost is length: a knuckle spends 17–22 mm on its slope
before it is a full ring, which leaves about 6.5 mm of full ring on A0 knuckles and
7 mm on the wing knuckles.

The knuckles sit in the fold grooves and under the spine, below the seat surface.

### Folding sequence

1. Closed: wings stand together above the spine, the four legs hang below in one row.
2. Swing both wings down flat. Over the last 20° they push the trestles out to
   16°. Latches are not modelled yet.
3. Set down. To close, lift the stool and fold the wings up: the legs fall back
   into the row under their own weight.

When closed, the legs hang on the centre plane and the pack is 71 mm thick.

### Pinch control (R9)

The fold grooves stay open while the stool is in use and only close when a wing is
folded up, so opening the stool cannot trap a finger in them. The stops are under
the seat beside the spine, away from where hands hold the wing tips.

### Carrying (R12)

Each wing has a hand slot shaped like a C: 28 mm wide and 96 mm long on its
centre line, with half-round ends, concentric with the seat's arc at 122 mm
radius (24 mm in from the rim) and centred on the seat's depth. The crown of its
upper end passes 45° over a span of about 20 mm and is printed without support,
as an accepted exception. The two slots line up when the stool is closed, so a hand or a strap goes
through both wings above the spine.

## 4. Dimensions

Values are in `cad/params.scad`; this table repeats the ones that define the product.

| Parameter | Value | Note |
|-----------|-------|------|
| Seat | 320 × 245 | D shape, `seat_r` 160, `seat_d` 245 = print height |
| `seat_h` | 440 | Top of seat above ground |
| `ch_half` | 16 | Chassis half width; wing seams at X = ±16 |
| `groove` | 9 | Fold groove, and depth of the wing axes |
| `a0_z` | −26 | Trestle pin below seat top |
| `skirt_bot` | 34 | Skirt bottom below seat top |
| `leg_d` | 30 | Round rod, nominal; measure the real diameter |
| `leg_splay` | 16° | Trestle angle when open |
| `leg_cant` | 0° | The legs are square to the spine, so they fold parallel |
| `leg_len` | 399 | Derived from `seat_h` and the foot; 4 legs = 1.6 m of the 2.4 m stock |
| `leg_y` | 24, 79, 134, 189 | Socket Y positions: T1, T2, T1, T2 |
| Feet on ground | ≈ 238 wide × 110 deep, skewed 55 | Parallelogram of foot centres, all inside the seat's depth. |
| **Open size** | 320 × 245 × 440 | Measured, with feet. |
| **Closed size** | 597 × 245 × 71 | Measured, with feet. 135 mm of wing above the spine, 462 mm of leg and foot below. |

The seat is 320 × 245, not 320 × 320: seat depth equals print height. A full 320 mm
depth would need a second fold line with a hinge ridge across the seat; see section 9.

## 5. FDM rules for the 0.8 mm nozzle

| Parameter | Default | Rule |
|-----------|---------|------|
| `ew` extrusion width | 0.9 | All wall thicknesses are whole multiples of `ew`. |
| `lh` layer height | 0.4 | Axial features are whole multiples of `lh`. |
| Minimum wall | 2 × `ew` = 1.8 | Structural walls ≥ 3 × `ew`; knuckle walls ≥ 4 × `ew`. |
| Minimum detail | 2.0 | No text, ribs or slots finer than this. |
| `hinge_clear_r` | 0.5 | Radial pin clearance. Coupon sweeps 0.3–0.7. |
| `hinge_clear_ax` | 0.8 | Axial gap between knuckles = 2 layers. |
| `thrust_ax` | 0.4 | Axial gap below and above the one thrust knuckle of each wing and trestle = 1 layer. It alone sets the play along the spine: 0.8 per body, down from 1.6. |
| `cpl_gap` | 0.2 | Gap between the coupling finger and the lever wall it pushes (was the 0.5 running clearance). |
| `socket_clear` | 0.3 | Radial, on measured dowel diameter. |
| Pin / knuckle | Ø12 / Ø20 | |
| Max overhang | 45° | Knuckle ends are 45° cone-in-cone; horizontal bores are teardrop. |

Material: PETG for the stool. Print the coupons in the same PETG, because the
clearance that frees cleanly is material-specific (PETG strings and fuses across
small gaps more readily than PLA).

## 6. Print posture and build volume

- Spine vertical, the Y = 0 end on the bed. Every body starts on the bed as a
  continuous extrusion, so no body begins in mid-air.
- Wings at 70° (20° short of fully folded), trestles swung out 6°, so every hinge is
  mid-travel and all three hinge lines are reachable from outside.
- Measured envelope: 130 × 228 × 245 mm.
  **Required build volume: 140 × 253 × 250 mm or more**, with 5 mm margin.
- Reference printer: Bambu Lab A1, 256 × 256 × 256 mm, 0.8 mm hotend, PETG. It fits
  with 6 mm to spare in one bed direction and in height. It does not fit a
  220 × 220 bed.
- The A1 moves the bed in Y. Orient the print so its 228 mm direction lies along the
  bed's travel, which is the stiff direction of the standing part.
- Leg sockets print as near-horizontal bores with a flat-topped teardrop roof. The
  four roofs are the only bridges in the print: 12.7 mm wide, about 2400 mm² in
  total. Each boss is filled in at 45° down to its plate. The first boss starts
  near the bed; the others are higher up. The wedge above each boss narrows as
  it rises, so it needs nothing under it. The screw holes are teardrops, so their roofs need no support.
- The coupling finger and lever stand on the bed and are 7.2 mm tall. The chassis
  is cut away around them and closes over them as a tent, at 45° or steeper.
- The lock fins start 211 mm up, growing out of the trestle shoulders at 45°; the
  teeth are part of the last wing knuckles. The chassis is cut away around both,
  open to the rear edge.
- `scripts/check.py` confirms from the exported mesh that the print is exactly five
  separate bodies, all standing on the bed, with no other surface past 45°.
- Solid volume is about 1385 cm³ (1.8 kg of PETG if printed solid). The real mass
  depends on walls and infill and has to come from the slicer.
- Files: `cad/print/bench_print.scad` (the stool), `cad/print/coupon_hinge.scad`
  (the bottom 80 mm of the spine with all three hinges, 82 × 98 × 80 mm) and
  `cad/print/foot.scad`.
- `cad/print/bench_mini.scad` is the same print at half scale (65 × 121 × 123 mm)
  for a 0.4 mm nozzle and 0.2 mm layers, to try the mechanism before the full
  print. Lines and layers scale with it; the hinge clearances do not, and are
  set in real millimetres (`mini_clear_r` 0.3, `mini_clear_ax` 0.4). Its legs
  are Ø15 × 197 mm. It says nothing about strength.

## 7. Wood legs (R7)

- Stock is a round wooden rod, Ø30 × 2400 mm (confirmed). The nominal 30 mm still
  has to be measured with calipers before the socket coupon is printed.
- Socket depth 45 mm (1.5 rod diameters; it was 56), and the socket tops sit
  23 mm below the trestle pin (27 before), which is as close as the two trestles
  allow without touching. Together that makes the leg carriers 15 mm lower.
  Sockets are diameter `leg_d + 2 × socket_clear`.
- Retention: one 4 mm wood screw through a 4.5 mm hole in the trestle plate, crosswise into the leg at mid socket depth. Removable, so a leg can be replaced.
- Leg ends are cut square. The feet provide the angle.

### Feet

Each leg ends in a printed cap: a cup 25 mm deep around the rod with a sole cut at
the leg's angle, 16°, so it lies flat on the ground when the stool is open. The
four caps are identical, because a cap can turn on its rod. They are a push fit
(`foot_clear` 0.15 mm radial) and print sole-down
with no supports, about 45 × 37 × 34 mm each. They are separate small prints, not
part of the print-in-place assembly, and could be printed in TPU for grip.

## 8. Repo and CAD architecture

OpenSCAD (installed, 2026.04) is the CAD tool: the design is parametric profiles,
extrusions and poses, and plain-text sources diff well. Layout:

```
cad/
  params.scad          single source of truth for every dimension and clearance
  lib/                 util, hinge (stations and sloped knuckles)
  model.scad           includes everything and defines the posable bodies
  parts/               chassis, wing, trestle (with socket, leg and foot), coupling, lock
  checks/collide.scad  intersection of two bodies at a pose
  checks/coupling.scad section through the coupling at a wing angle, for clearances
  print/               bench_print, bench_mini, coupon_hinge, foot
  assembly.scad        one model, posed by `pose` = "open" | "closed" | "print" | 0..1
  print/               bench_print.scad, coupon_hinge.scad, coupon_socket.scad
scripts/check.py       collisions, sizes, bed fit, body count, overhangs
scripts/render.sh      stills and the open/close animation, into docs/renders/
scripts/render_mech.py section views of the mechanism (assembly.scad with cut_y)
scripts/render_scene.py the stool laid into a real photograph (Poly Haven, CC0; scripts/get_scene_assets.py)
scripts/fem.py         finite element estimate; scripts/fem_plots.py draws its stress maps into docs/fem/
scripts/drawing.py     the technical drawing: line views, sections and dimensions from the model, docs/drawing/
out/                   generated STL and PNG (not committed)
docs/renders/          generated stills, sequence strip, open_close.mp4, frames/ for the page slider
```

Rules that keep the model honest:

- Parts never contain literal dimensions; they read `params.scad`. Everything is
  included into one scope, so `-D name=value` on the command line overrides a
  parameter for the whole model.
- Every view on the design board is rendered from `assembly.scad` with a different
  `pose`, which is what guarantees R14's "same components and proportions".
- `python3 scripts/check.py` runs before any export: no body intersections in open,
  closed, print and intermediate poses, knuckles and pins included; the print fits
  the A1 with margin; it is five separate bodies on the bed; nothing needs support.
  A minimum-wall check against `ew` is still to add.

## 9. Alternatives considered

| Layout | Why not |
|--------|---------|
| 2 × 2 panel grid, or hub + 4 petals with corner gussets | Full 320 × 320 seat, but 15+ bodies and inclined PIP axes. Too risky for a first prototype. |
| Rectangular 320 × 320, or full Ø320 circle, with rear tail flaps hinged across the spine | Reaches 320 mm depth, but the flap hinge must sit on the top face and leaves a ridge about 5 mm high across the seat, and the pack grows. Dropped in favour of the D shape. |
| Core split into front and rear halves linked across the middle | The link hinge either leaves a ridge under the sit bones or collides in the print pose. |
| Core printed lying along the bed diagonal | No second fold, but tops out near 320 × 290 and loads the wings across layers. |
| Folio v0: wings folding down around the legs, each resting on its trestle | Shortest pack (about 440 long), but the wing-to-trestle support is not at the end of its travel, so it needs a load-bearing prop. Replaced by v1. |
| Hub + 4 rectangular petals, no gussets | Cross-shaped seat with missing corners; petals cantilever. |
| Four slats rolling into a square tube around the legs | Smallest pack (about 100 × 100 × 500), but the seat cantilevers from one end, half the legs load their lock instead of a stop, and the slats bend across layers. |
| Diamond hub + 4 corner flaps (blintz fold) | Hub must fit the bed, so the seat tops out near 270 mm and the fold barely reduces the pack. |

## 10. Open risks

First print (2027-01-01, `bench_mini.stl`, half scale, 0.4 mm nozzle, no legs): the
assembly printed in place and the hinges came free. Three faults were observed: the
coupling leaves the carriers short of their stops until the seat is loaded; the
carriers swing freely when the stool is folded and shaken; and the parts slide
slightly against each other, along the spine. The model has since been changed
for all three (`cpl_gap`, the folded lock, `thrust_ax`); none of the changes has
been printed, so none is known to work. The pin clearances still add lost motion
to the coupling that `cpl_gap` does not remove.

00. The feet stand on a parallelogram, not a rectangle, and forward of the middle
   of the seat: on the centre line the support runs from Y = 52 to 162 of 245.
   Tipping backward is the first thing to check in a sit test.
0. Four legs can rock on uneven ground. The coupling finger is thin and untested,
   and a hard inward kick on a foot loads it with the whole leg's leverage.
1. Pin and stop forces are 2–4 kN, and the pins are loaded across layers. The
   sloped knuckles leave only 6.5–7 mm of full ring each. This is the first thing the
   coupon and the load test must answer.
2. Clearances are untested. PETG may fuse across the 0.5 mm radial and 0.8 mm
   axial gaps; the coupon exists to find out.
3. No latches or detents yet, so nothing holds the stool open when it is lifted.
4. The closed pack is about 600 mm long. Check that it carries acceptably.
5. Seat depth 245 mm is under the 320 mm target. Needs a sit test.
6. With the wings up only the folded lock holds the trestles, and only while the
   wings are held together; with the wings flat only the coupling finger keeps a
   trestle from folding inward. The one-layer gap at the thrust knuckles
   (`thrust_ax`) may fuse; set it to `hinge_clear_ax` if it does.
7. Tall, thin 245 mm print on a moving bed: wobble and layer shift near the top;
   may need reduced acceleration on the upper layers. Z margin on the A1 is 6 mm.
8. Socket bores put hoop stress across layers, and each roof is a 12.7 mm bridge.
9. Edges (R9): every extruded section has its outside corners rounded (1.5 mm) and
   its inside corners filleted (2 mm), and the seat's straight front edge is rounded as far as the bed allows. Edges
   that run across the print (ends of the flange and trestles, boss rims, the
   underside of the seat rim) are still sharp.
