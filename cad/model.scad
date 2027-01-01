// The stool as posable bodies. No top-level geometry: include this file.
// Everything shares one scope, so -D overrides of params reach every part.
include <params.scad>
include <lib/util.scad>
include <lib/hinge.scad>

$fn = 64;

a0_st = stations(a0_seq,
    thrust_lens(concat([kn_first], [for (i = [1 : len(a0_seq) - 1]) a0_lens[i]]),
                a0_thrust, hinge_clear_ax, thrust_ax),
    thrust_gaps(len(a0_seq), a0_thrust, hinge_clear_ax, thrust_ax));
wk_st = stations(wk_seq,
    thrust_lens(concat([kn_first], [for (i = [1 : len(wk_seq) - 1]) wk_lens[i]]),
                wk_thrust, hinge_clear_ax, thrust_ax),
    thrust_gaps(len(wk_seq), wk_thrust, hinge_clear_ax, thrust_ax));

include <parts/chassis.scad>
include <parts/wing.scad>
include <parts/trestle.scad>
include <parts/coupling.scad>
include <parts/lock.scad>

// Bodies by index: 0 C, 1 W1, 2 W2, 3 T1, 4 T2, 5-8 the legs from front to back
// (on T1, T2, T1, T2), 9-12 their feet.
// wa = wing angle (0 open .. wing_up), ta = trestle angle (0 closed .. leg_splay).
module side(i, ta) {   // odd i is on T1 (mirrored), even i on T2
    if (i % 2 == 1) mirror([1, 0, 0]) rot_xz([0, a0_z], ta) children();
    else rot_xz([0, a0_z], ta) children();
}

module body(i, wa, ta) {
    if (i == 0) chassis();
    if (i == 1) mirror([1, 0, 0]) rot_xz(wing_ax, wa) wing();
    if (i == 2) rot_xz(wing_ax, wa) wing();
    if (i == 3) side(i, ta) trestle("T1");
    if (i == 4) side(i, ta) trestle("T2");
    if (i >= 5 && i <= 8) side(i, ta) leg(leg_y[i - 5], leg_cant);
    if (i >= 9 && i <= 12) side(i, ta) foot(leg_y[i - 9], leg_cant);
}

module printed(wa, ta) { for (i = [0:4]) body(i, wa, ta); }
module legs(wa, ta)    { for (i = [5:8]) body(i, wa, ta); }
module feet(wa, ta)    { for (i = [9:12]) body(i, wa, ta); }

// Print pose: model Y becomes printer Z, rear edge on the bed.
module print_pose() {
    rotate([90, 0, 0]) printed(print_wing_a, print_trestle_a);
}
