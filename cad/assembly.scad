// One model, posed. Every view of the stool comes from this file.
//   openscad -D 'pose="open"' ...    "open" | "closed" | "print" | number 0..1
// A numeric pose sweeps closed (0) -> open (1): the wings come down and, over the
// last part of their travel, swing the trestles out.
//   -D anim=true with --animate N   opens and closes over one loop of $t
include <model.scad>

pose = "open";
show_legs = true;
show_feet = true;
show_ground = false;
show_bed = false;
anim = false;
// "all", or one material group for export to the renderer (scripts/render_hq.py)
part = "all";   // "all" | "printed" | "chassis" | "wings" | "trestles" | "legs" | "feet"
// A number here cuts the model open: only what lies behind this Y is kept, so the
// section is seen from the front (scripts/render_mech.py).
cut_y = undef;

function wing_angle(p) =
    p == "open" ? 0 : p == "closed" ? wing_up : p == "print" ? print_wing_a :
    cpl_on ? wing_up * (1 - p) : wing_up * (1 - min(1, 2*p));
// With the coupling the trestles follow the wings; without it they open second.
function trestle_angle(p) =
    p == "open" ? leg_splay : is_string(p) ? 0 :
    cpl_on ? cpl_ta(wing_angle(p)) : leg_splay * max(0, 2*p - 1);

print_col = "#ff5a1f";
wood_col  = "#c9a46c";
foot_col  = "#22282b";

module cutaway() {
    if (is_num(cut_y)) intersection() {
        children();
        translate([-1000, cut_y, -1000]) cube([2000, 1000, 2000]);
    } else children();
}

module stool(wa, ta) {
    cutaway() {
        if (part == "all" || part == "printed") color(print_col) printed(wa, ta);
        if (part == "chassis") color(print_col) body(0, wa, ta);
        if (part == "wings") color(print_col) for (i = [1, 2]) body(i, wa, ta);
        if (part == "trestles") color(print_col) for (i = [3, 4]) body(i, wa, ta);
        if (show_legs && (part == "all" || part == "legs")) color(wood_col) legs(wa, ta);
        if (show_legs && show_feet && (part == "all" || part == "feet"))
            color(foot_col) feet(wa, ta);
    }
}

// Smooth open-and-close over one loop: 0 closed, 0.5 open, 1 closed again,
// with a short hold at each end.
function ease(x) = x*x*(3 - 2*x);
function loop_pose(t) = let (u = t < 0.5 ? t*2 : (1 - t)*2)
    ease(min(1, max(0, (u - 0.1) / 0.8)));

module ground() {
    color("#e9e6df") translate([-320, -160, -seat_h - 2]) cube([640, 560, 2]);
}

// How far to lift the stool so its feet rest on the ground at trestle angle ta
// (the chassis is the fixed body, so closed feet would otherwise dip below it).
function lift(ta) = let (reach = (seat_h + a0_z + leg_off*sin(leg_splay)) / cos(leg_splay))
    -seat_h - (a0_z - reach*cos(ta) + leg_off*sin(ta) - foot_r*sin(leg_splay - ta));

module standing(wa, ta) {
    translate([0, 0, show_ground ? lift(ta) : 0]) stool(wa, ta);
    if (show_ground && part == "all") ground();
}

if (anim) {
    p = loop_pose($t);
    standing(wing_angle(p), trestle_angle(p));
} else if (pose == "print") {
    // centre the envelope on the bed (printer Y = -model Z)
    z_hi = -groove + (seat_r - ch_half) * sin(print_wing_a);
    z_lo = a0_z - boss_top - boss_len;
    translate([0, (z_hi + z_lo)/2, 0]) color(print_col) print_pose();
    if (show_bed && part == "all") color("#3a3a3a")
        translate([-bed[0]/2, -bed[1]/2, -2]) cube([bed[0], bed[1], 2]);
} else {
    standing(wing_angle(pose), trestle_angle(pose));
}

echo(str("leg_len = ", leg_len));
