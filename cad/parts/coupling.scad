// Coupling between a wing and its trestle: a finger under the wing pushes a lever
// on the trestle. The finger's tip is treated as a pin of diameter cpl_pin_d.
// Drawn for the right side (W2, T2). Included by model.scad.

cpl_b0 = atan2(a0_z - wing_ax[1], -wing_ax[0]) + 360 + cpl_lead;   // pin direction, wing open
function cpl_pin(wa) = [wing_ax[0] + cpl_arm_r*cos(cpl_b0 + wa),
                        wing_ax[1] + cpl_arm_r*sin(cpl_b0 + wa)];
// direction and distance of the pin from A0
function cpl_psi(wa) = let (p = cpl_pin(wa)) atan2(p[1] - a0_z, p[0]);
function cpl_dist(wa) = let (p = cpl_pin(wa)) norm([p[0], p[1] - a0_z]);
// wing angle at which the pin enters the fork: from there to open, the trestle
// turns by exactly leg_splay
function cpl_solve(lo, hi, n) = n == 0 ? (lo + hi)/2 : let (m = (lo + hi)/2)
    cpl_psi(0) - cpl_psi(m) < leg_splay ? cpl_solve(m, hi, n - 1) : cpl_solve(lo, m, n - 1);
cpl_wa_e = cpl_solve(0, 60, 40);
// trestle angle that the coupling imposes at wing angle wa (0 once the pin is out)
function cpl_ta(wa) = wa >= cpl_wa_e ? 0 : cpl_psi(wa) - cpl_psi(cpl_wa_e);

cpl_hw = cpl_pin_d/2 + hinge_clear_r;    // half width of the slot
// how far ahead of the finger the trestle must be for the running clearance to apply
cpl_free = asin((hinge_clear_r - cpl_gap) / cpl_dist(0)) + 0.5;

// Lever on the trestle that the pin pushes: a wall on the leading side of the
// pin, a root beside the hinge pin, and a column down to the trestle shoulder.
// Relative to A0, trestle closed. Everything the pin can sweep is cut away, for
// any trestle angle at or beyond the one the coupling imposes, so the legs can
// also be opened by hand first.
module cpl_fork_2d() {
    psi = cpl_psi(cpl_wa_e);
    d0 = cpl_dist(0);                    // pin distance when open
    w = cpl_hw + cpl_prong;
    intersection() {
        difference() {
            round2d(1, 0) union() {
                rotate(psi) translate([a0_bore, 0]) square([cpl_reach - a0_bore, w]);
                hull() {
                    rotate(psi) translate([a0_bore, -w]) square([d0 - cpl_hw - a0_bore, w]);
                    rotate(-leg_splay) translate([skirt_in + 0.3, t_zf() - 1])
                        square([skirt_w - 1, 1.5]);
                }
            }
            // The finger's path while it drives: the lever's wall follows it
            // with no more than cpl_gap, since the two never print face to face
            // and any gap here is travel the legs lose.
            for (wa = [0 : 0.5 : cpl_wa_e + 0.5])
                rotate(-cpl_ta(wa)) translate([0, -a0_z]) cpl_finger_2d(wa, cpl_gap);
            // Everywhere else the finger can be, with the trestle ahead of it
            for (ta = [0 : 2 : leg_splay], wa = [0 : 2 : wing_up])
                if (cpl_ta(wa) + cpl_free <= ta + 0.01)
                    rotate(-ta) translate([0, -a0_z]) cpl_finger_2d(wa, hinge_clear_r);
            circle(r = a0_bore);
        }
        // when open: on its own side of the centre and below the chassis bar
        rotate(-leg_splay) translate([t_split, -100])
            square([100, 100 - wing_t_root - a0_z - hinge_clear_r - 0.1]);
    }
}

// Finger under the wing: a curved bar around the wing hinge, from the stop rib to
// the tip that pushes the lever. Absolute, at wing angle wa; grow adds clearance.
module cpl_finger_2d(wa = 0, grow = 0) {
    t = cpl_pin_d/2 + grow;
    translate(wing_ax) rotate(wa) {
        intersection() {
            difference() { circle(r = cpl_arm_r + t); circle(r = cpl_arm_r - t); }
            polygon([[0, 0], for (b = [cpl_b0 : 4 : cpl_rib_dir + 4]) 3*cpl_arm_r*[cos(b), sin(b)]]);
        }
        rotate(cpl_b0) translate([cpl_arm_r, 0]) circle(r = t);
    }
}

module cpl_wing() { along_y(cpl_len) cpl_finger_2d(); }

// A cut that is the 2D child from the bed up to h, then closes to a point over L,
// so that what grows back above it needs no support. c is a point inside it.
module cpl_tent(h, c, L) {
    translate([0, -1, 0]) along_y(h + 1) children();
    translate([0, h, 0]) rotate([90, 0, 0]) mirror([0, 0, 1]) translate([c[0], c[1], 0])
        linear_extrude(L, scale = 0.01) translate(-c) children();
}

// What the chassis must leave free on the right side.
module cpl_window() {
    // the fork and its column, over the trestle's travel
    cpl_tent(cpl_len + hinge_clear_ax, [cpl_tent_c[0], a0_z + cpl_tent_c[1]], cpl_tent[0])
        for (ta = [0 : 1 : leg_splay]) translate([0, a0_z]) rotate(ta)
            offset(delta = hinge_clear_r) cpl_fork_2d();
    // the finger, over the wing's travel
    ro = cpl_arm_r + cpl_pin_d/2 + hinge_clear_r;
    cpl_tent(cpl_len + hinge_clear_ax, cpl_pin(cpl_wa_e), cpl_tent[1]) translate(wing_ax)
        intersection() {
            // down to the chassis knuckle itself, so the finger has its clearance
            // on the inside too
            difference() { circle(r = ro); circle(r = wk_r); }
            polygon([[0, 0], for (b = [cpl_b0 - cpl_win_lead : 4 : cpl_win_end]) 2*ro*[cos(b), sin(b)]]);
        }
}
