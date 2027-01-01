// party-bench: single source of truth for every dimension and clearance.
// Units: mm and degrees. Frame: X across the seat, Y along the spine (sitter
// faces -Y, toward the straight edge), Z up. Seat top is Z = 0; the ground is Z = -seat_h.
// Sections are drawn in XZ and extruded along Y. In the print pose Y is up.

// --- Printer and process (0.8 mm nozzle, PETG, Bambu Lab A1) ---
ew = 0.9;               // extrusion width
lh = 0.4;               // layer height

bed = [256, 256, 256];  // build volume, to confirm against the machine spec
bed_margin = 5;         // kept free on every side

// --- Small test print (print/bench_mini.scad), for a 0.4 mm nozzle ---
// The whole model is scaled by mini_scale, which turns the 0.9 mm lines and 0.4 mm
// layers into 0.45 and 0.2. The hinge clearances are not scaled with it: they are
// given here in real millimetres, as printed.
mini_scale    = 0.5;
mini_clear_r  = 0.3;    // radial hinge clearance of the small print
mini_clear_ax = 0.4;    // axial hinge clearance of the small print: two 0.2 mm layers
mini_thrust_ax = 0.2;   // and at the thrust knuckles: one layer

// --- Clearances (calibrate with the coupon) ---
hinge_clear_r  = 0.5;   // radial: pin to bore, knuckle to neighbouring body
hinge_clear_ax = 2 * lh;// axial: knuckle to knuckle
// Each wing and each trestle has one thrust knuckle, with this smaller gap below
// and above it. It alone sets how far the body can slide along the spine (twice
// this); every other knuckle keeps hinge_clear_ax. Set it to hinge_clear_ax to
// have no thrust knuckles.
thrust_ax      = lh;
socket_clear   = 0.3;   // radial, leg to socket

stop_gap       = 0.2;   // modelled gap at faces that touch in use

// --- Seat: D shape, arc radius seat_r, straight front edge at Y = 0 ---
seat_r = 160;
seat_d = 245;           // = print height
seat_h = 440;           // seat top above ground
seat_cy = seat_d - seat_r;  // Y of the arc centre
wing_t_root = 14;
wing_t_tip  = 10;
// Saddle: one scoop per wing, cut into the seat top. Zero at the spine, where the
// hinge knuckles are, which leaves a ridge down the middle.
saddle_depth = 5;
saddle_x     = [28, 82, 152];   // scoop starts, is deepest, ends
saddle_y     = [150, 228];      // deepest, ends (toward the back)
saddle_front = 0.6;             // share of the depth left at the front edge
saddle_min_t = 6;               // least wing thickness under the scoop
edge_r = 6;             // rounding of the seat's edges along the straight front, which
                        // stands on the bed: an arc that leaves the bed at 45 degrees
sec_rv = 1.5;           // radius on the outside corners of every section
sec_rc = 2;             // fillet in the inside corners of every section
rim_rt = 4;             // seat rim: radius of the top edge
rim_rb = 4;             // seat rim: radius of the bottom edge, and the lip's overhang

// --- Chassis (fixed spine body C) ---
ch_half      = 16;      // half width; the wing seams are at X = +-ch_half
groove       = 9;       // depth and width of the fold groove = wing axis depth
groove_clear = 0.5;
skirt_w      = 5;       // skirt wall, X
skirt_bot    = 34;      // skirt bottom below seat top
flange_out   = 32;      // the skirt bottom widens to this X: trestle stop face
flange_t     = 5;
// Arc key: a ridge under each flange, concentric with A0, that drops into a groove
// in the trestle shoulder as the trestle opens. It stops the trestle from sliding
// or twisting sideways under the flange.
key_r = 25;             // radius of the ridge centre line from A0
key_w = 5 * ew;
key_d = 3;              // depth below the flange

// --- Hinges, general ---
kn_first = 8;           // length of the first knuckle, which starts on the bed

// --- Wing hinges A1 (W1) and A2 (W2); pins belong to C ---
wing_ax     = [ch_half, -groove];   // A2 in XZ; A1 is its mirror
wing_pin_d  = 10;      // the pins bend between the chassis knuckles: keep them thick
wing_kn_d   = 17;
wing_hinge_len = 238;
// stop rib depth below the wing underside: down to just above the flange, to give
// the wing the longest lever on its pin
wing_stop_h = skirt_bot - flange_t - wing_t_root - groove_clear;
wing_rib_w  = 5 * ew;
wing_up     = 90;       // wing angle when folded up (0 = open, flat)

// --- Trestle hinge A0 (T1, T2 on a pin that belongs to C) ---
a0_z   = -26;           // A0 below seat top, on X = 0
pin_d  = 12;
kn_d   = 20;
a0_len = 236;           // pin and trestles run this far from the front edge
t_neck_ang = -70;       // direction from A0 to the trestle neck (0 = +X, -90 = down)
t_neck_r   = 2.5;
t_split    = 0.5;       // half gap between T1 and T2 under the pin

// --- Trestles and legs. Folded, the four legs hang in one row on the centre plane,
// under the pin, all parallel. They alternate: T1 carries the first and third,
// T2 the second and fourth. All four are the same length.
leg_splay  = 16;        // trestle angle when open (0 = hanging, closed)
leg_cant   = 0;         // leg lean along Y; zero keeps the folded legs parallel
leg_d      = 30;        // wood rod, nominal; measure the real one
leg_off    = 0;         // leg axis offset from X = 0 when closed: on the centre plane
leg_y      = [24, 79, 134, 189];   // socket Y of the four legs, front to back
boss_wall  = 4 * ew;
boss_top   = 23;        // boss top below A0
socket_floor = 4;
socket_depth = 45;
plate_out  = 25.5;      // trestle plate outer face, X, when closed
plate_t    = 4 * ew;
shoulder_t = 9;
trestle_len = a0_len;
flange_end  = 30;       // length of the rounded end of each flange
boss_ch     = 2;        // chamfer on the mouth of every leg socket
boss_fillet = 6;        // fillet in the inside corners of each socket boss
boss_nest_min = 1;      // least gap between a socket's wedge and the next socket's corbel

screw_d   = 4.5;        // clearance hole for a 4 mm wood screw into each leg

// --- Coupling: the wings drive the trestles ---
// A pin under each wing drops into a fork on its trestle over the last part of the
// wing's travel, and swings the legs out; lifting the wing pulls them back in. With
// the wings up the pin is clear of the fork and the trestles hang free. All of it
// sits in the first few millimetres above the bed.
cpl_on    = true;       // false: no coupling, wings and trestles move independently
cpl_len   = 18 * lh;    // height of the finger and the lever above the bed (along Y)
cpl_pin_d = 4.5;        // thickness of the finger; its tip is a pin of this diameter
cpl_lead  = 3.4;        // degrees short of the line A2-A0 where the tip rests when open
cpl_prong = 2.5;        // lever wall beside the tip's path
cpl_gap   = stop_gap;   // gap between the tip and that wall while it pushes
cpl_reach = 14;         // lever outer radius from A0
cpl_rib_dir  = 282;     // direction from the wing axis where the finger meets the stop rib
cpl_win_lead = 18;      // the chassis window opens this many degrees ahead of the tip
cpl_win_end  = 278;     // and ends at this direction from the wing axis
cpl_tent     = [14, 9]; // height over which the lever and finger windows close to a point
cpl_tent_c   = [11.5, 2];   // point the lever window closes to, from A0
cpl_foot_arc = [240, 300];  // sector of the pin's foot, under the hinge pin

// --- Lock for the folded stool (parts/lock.scad), at the rear end of the spine ---
lock_on   = true;
lock_a    = [128, 143]; // the tooth's sector round the wing axis, wing open (0 = +X)
lock_r    = 12.5;       // tooth tip, from the wing axis
lock_top  = 0.5;        // the open tooth stays this far below the seat top
lock_fin_a   = 22;      // angular width of the fin's head, seen from the wing axis
lock_fin_len = 25;      // length of the fin along the spine, with its 45 degree start
lock_gap  = stop_gap;   // gap between tooth and fin when locked

// --- Hand slot through each wing (aligned when closed) ---
// A C that follows the seat's arc, centred on the seat's depth.
slot_r   = 122;         // radius of its centre line, from the arc centre
slot_w   = 28;
slot_len = 96;          // overall, along the centre line
slot_cy  = seat_d / 2;  // Y of its middle

// --- Feet (four identical caps, printed separately) ---
foot_clear = 0.15;      // radial; a push fit on the rod
foot_wall  = 3 * ew;
foot_depth = 25;        // how far the rod sits in the cup
foot_floor = 5;         // sole thickness on the leg axis
foot_flare = 1;         // the cap widens by this much toward the sole

// --- Print pose ---
print_wing_a    = 70;   // wing angle in the print pose
print_trestle_a = 6;    // trestle angle in the print pose
coupon_h = 80;          // height of the hinge test coupon

// --- Derived ---
boss_r   = leg_d/2 + socket_clear + boss_wall;
boss_len = socket_floor + socket_depth;
leg_top  = boss_top + socket_floor;      // leg top below A0
leg_len  = ((seat_h + a0_z + leg_off*sin(leg_splay)) / cos(leg_splay) - leg_top)
           / cos(leg_cant) - foot_floor;
foot_r    = leg_d/2 + foot_clear + foot_wall;
// wing thickness left under the deepest point of the saddle
saddle_t = wing_t_root - (wing_t_root - wing_t_tip)
    * (saddle_x[1] - ch_half - stop_gap - wing_rib_w)
    / (seat_r - ch_half - stop_gap - wing_rib_w) - saddle_depth;
skirt_in = ch_half - skirt_w;

// Knuckles print with a 45 degree underside that grows out of their own body, so
// each one spends `slope` of its length before it is a full ring.
a0_r    = kn_d/2;
a0_cut  = a0_r + hinge_clear_r;          // other bodies stay outside this radius
a0_bore = pin_d/2 + hinge_clear_r;
a0_s0_C = -wing_t_root - a0_z;           // A0 to the chassis bar above it
a0_slope_T = a0_cut + a0_r;
a0_slope_C = a0_s0_C + a0_r;
// two knuckles per trestle, one near each leg
// with the coupling, the first station only holds the foot of the pin ("P")
a0_seq  = [cpl_on ? "P" : "C", "T1", "C", "T2", "C", "T1", "C", "T2", "C"];
a0_full = (a0_len - kn_first - 4*a0_slope_T - 4*a0_slope_C - 8*hinge_clear_ax) / 8;
a0_lens = [for (b = a0_seq) b == "C" ? a0_slope_C + a0_full : a0_slope_T + a0_full];
a0_thrust = [1, 3];     // thrust stations: the first knuckle of T1 and of T2

wk_r    = wing_kn_d/2;
wk_cut  = wk_r + hinge_clear_r;
wk_bore = wing_pin_d/2 + hinge_clear_r;
wk_slope = wk_cut + wk_r;
cpl_arm_r = wk_cut + cpl_pin_d/2;        // pin axis from the wing axis
wk_seq  = ["C", "W", "C", "W", "C", "W", "C", "W", "C", "W"];
wk_full = (wing_hinge_len - kn_first - 9*wk_slope - 9*hinge_clear_ax) / 9;
wk_lens = [for (b = wk_seq) wk_slope + wk_full];
wk_thrust = [1];        // thrust station: the first wing knuckle

// --- Sanity ---
assert(plate_t >= 3*ew && skirt_w >= 3*ew, "structural walls >= 3 x ew");
assert(a0_r - a0_bore >= 3*ew && wk_r - wk_bore >= 3*ew, "knuckle walls >= 3 x ew");
assert(leg_off + boss_r <= plate_out + 0.01, "boss must not pass the plate face");
// gap between a socket's upper wedge and the next socket's corbel, when folded
boss_nest = (min([for (i = [1:3]) leg_y[i] - leg_y[i-1]]) - 2*boss_r*sqrt(2)) / sqrt(2);
assert(boss_nest >= boss_nest_min, "sockets in the row need room to nest with clearance");
assert(plate_out - plate_t >= boss_r + 2*hinge_clear_r, "a plate must clear the other trestle's sockets");
assert(saddle_t >= saddle_min_t, "wing too thin under the saddle");
assert(saddle_x[0] >= ch_half + wk_cut, "saddle must start outside the wing knuckles");
plate_round = trestle_len - leg_y[3] - boss_r;   // length of the plate's rounded rear end
assert(plate_round >= 2*boss_fillet, "the plate needs room behind the last socket for its rounded end");
assert(trestle_len <= seat_d, "trestles must not pass the back of the seat");
assert(a0_cut <= skirt_in, "A0 knuckle must fit between the skirts");
assert(a0_full >= 6 && wk_full >= 6, "knuckles need at least 6 mm of full ring");
assert(wing_t_tip >= rim_rt + rim_rb, "rim radii must fit the wing tip");
assert(seat_d + bed_margin <= bed[2], "seat depth must fit the printer Z");
