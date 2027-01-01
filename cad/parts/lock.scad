// Lock for the folded stool: a tooth on the last knuckle of each wing and a fin on
// its trestle, at the rear end of the spine. With the wings up, the tooth stands
// in the fin's way and the trestle cannot swing out; as the wings come up over
// their last degrees the tooth pushes the fin, and the legs, home. It holds for as
// long as the wings are held together: a push on the legs turns into a push that
// opens the wings. Drawn for the right side (W2, T2). Included by model.scad.

lock_st = wk_st[len(wk_st) - 1];           // the wing knuckle that carries the tooth
lock_d0 = lock_a[1] + wing_up;             // direction of the tooth's flank, wings up
lock_w  = [wing_ax[0], wing_ax[1] - a0_z]; // wing axis seen from A0

module lock_sector(r, a0, a1) {
    polygon([[0, 0], for (a = [a0 : (a1 - a0)/12 : a1 + 0.01]) r*[cos(a), sin(a)]]);
}

// Tooth, absolute, wing open. Its top stays below the seat top.
module lock_tooth_2d() {
    translate(wing_ax) round2d(0.8, 0) intersection() {
        difference() { lock_sector(lock_r, lock_a[0], lock_a[1]); circle(r = wk_r - 1); }
        translate([-50, -50]) square([100, 50 - wing_ax[1] - lock_top]);
    }
}

module lock_wing() {
    knuckle(wing_ax, lock_st[1], lock_st[2], 0, wk_cut) lock_tooth_2d();
}

// Fin on the trestle, relative to A0, trestle closed: a head beside the tooth's
// flank and a column down to the shoulder, clear of the hinge pin and of the wing
// knuckle at every trestle angle.
module lock_base_2d() {
    rotate(-leg_splay) translate([skirt_in + 0.3, t_zf() - 1]) square([skirt_w - 1, 1.5]);
}
module lock_fin_2d() {
    intersection() {
        difference() {
            round2d(1, 0) hull() {
                translate(lock_w) difference() {
                    intersection() {
                        lock_sector(lock_r, lock_d0, lock_d0 + lock_fin_a);
                        rotate(lock_d0) translate([0, lock_gap]) square(2*lock_r);
                    }
                    circle(r = wk_cut);
                }
                lock_base_2d();
            }
            circle(r = a0_cut);
            for (ta = [0 : 1 : leg_splay]) rotate(-ta) translate(lock_w) circle(r = wk_cut);
        }
        // when open: on its own side of the centre and below the chassis bar
        rotate(-leg_splay) translate([t_split, -100])
            square([100, 100 - wing_t_root - a0_z - hinge_clear_r - 0.1]);
    }
}

// The fin starts above the bed: its underside rises at 45 degrees from the
// shoulder it grows out of. grow widens it and lowers its underside.
lock_dir = -90 - leg_splay;    // from A0, square to the shoulder's face
lock_s0  = -t_zf();            // and as far as that face
module lock_fin(grow = 0, y1 = trestle_len) {
    knuckle([0, a0_z], trestle_len - lock_fin_len - (grow > 0 ? hinge_clear_ax : 0), y1,
            lock_dir, lock_s0)
        translate([0, a0_z]) offset(delta = grow) lock_fin_2d();
}

// Largest trestle angle the tooth allows at wing angle wa: the corners of the
// fin's head must stay on their side of the tooth's flank.
function lock_corner(r, ta) = rot2(lock_w + r*[cos(lock_d0), sin(lock_d0)]
    + lock_gap*[-sin(lock_d0), cos(lock_d0)], ta) - lock_w;
function lock_clear(wa, ta) = min([for (r = [wk_cut, (wk_cut + lock_r)/2, lock_r])
    let (q = lock_corner(r, ta), a = atan2(q[1], q[0]) + 360)
        norm(q) > lock_r ? 90 : a - (lock_a[1] + wa)]) >= 0;
function lock_solve(wa, lo, hi, n) = n == 0 ? lo : let (m = (lo + hi)/2)
    lock_clear(wa, m) ? lock_solve(wa, m, hi, n - 1) : lock_solve(wa, lo, m, n - 1);
function lock_ta(wa) = !lock_on ? leg_splay
    : lock_clear(wa, leg_splay) ? leg_splay : lock_solve(wa, 0, leg_splay, 24);

// What the chassis must leave free at the rear, right side: the fin over the
// trestle's travel and the tooth over the wing's, open to the rear edge.
module lock_window() {
    for (ta = [0 : 1 : leg_splay]) rot_xz([0, a0_z], ta) lock_fin(hinge_clear_r, seat_d + 1);
    y0 = lock_st[1] + wk_cut - (wk_r - 1)*cos(lock_a[0]) - hinge_clear_ax - lh;
    translate([0, y0, 0]) along_y(seat_d + 1 - y0) translate(wing_ax)
        lock_sector(lock_r + hinge_clear_r, lock_a[0] - 4, lock_d0 + 4);
}
