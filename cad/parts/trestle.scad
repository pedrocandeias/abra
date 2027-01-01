// T2: carrier of the two right legs, drawn closed (hanging). T1 is built mirrored in X
// with its own knuckle position. Hinges on A0; its shoulder bears on the
// chassis flange when swung out to leg_splay. Included by model.scad.

// Stop face: lies flat under the flange when the trestle is rotated by leg_splay.
function t_zf() = -skirt_bot - a0_z - stop_gap;
function t_p0() = rot2([skirt_in, t_zf()], -leg_splay);

// Top of the shoulder (the stop face) in the closed pose: z at a given x.
function t_x1() = (flange_out - t_zf()*sin(leg_splay)) / cos(leg_splay);
function t_p1() = rot2([t_x1(), t_zf()], -leg_splay);
function t_top(x) = let (a = t_p0(), b = t_p1()) a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0]);

// Section relative to A0 (origin), closed pose, full length: a shoulder under the
// flange, a plate hanging from it, and the root block beside the pin.
module trestle_full_2d() {
    p0 = t_p0();
    p1 = t_p1();
    plate_in = plate_out - plate_t;
    bot = -(boss_top + boss_len);
    difference() {
        round2d(sec_rv, sec_rc) union() {
            polygon([
                p0, p1, [p1[0], p1[1] - shoulder_t],
                [plate_out, t_top(plate_out) - shoulder_t], [plate_out, bot], [plate_in, bot],
                [plate_in, t_top(plate_in) - shoulder_t], [p0[0], p0[1] - shoulder_t]
            ]);
            // root block under the pin, on this trestle's side of the centre
            translate([t_split, p0[1] - shoulder_t])
                square([p0[0] - t_split, shoulder_t - p0[1]]);
        }
        circle(r = a0_cut);
        // groove for the arc key under the flange
        rotate(-leg_splay) key_2d(hinge_clear_r, 20);
    }
}

// Everything a boss may occupy: this trestle's side below its stop face, and,
// below the other trestle's root, the width of the socket across the centre.
module trestle_env_2d() {
    p0 = t_p0();
    p1 = t_p1();
    difference() {
        union() {
            round2d(sec_rv, 0)
                polygon([[t_split, -400], [t_split, 0], [p0[0], 0], p0, p1, [p1[0], -400]]);
            translate([-boss_r - 1, -400]) square([boss_r + 2, 400 - boss_top]);
        }
        circle(r = a0_cut);
        rotate(-leg_splay) key_2d(hinge_clear_r, 20);
    }
}

// Knuckle ring with the neck that joins it to the root block.
module trestle_a0_2d() {
    circle(r = a0_r);
    rotate(t_neck_ang) translate([a0_r + 1.5, 0]) circle(r = t_neck_r);
}

// Leg frame: origin at the leg top, leg pointing -Z, leaning along Y by cant.
module leg_frame(y, cant) {
    translate([leg_off, y, a0_z - leg_top]) rotate([cant, 0, 0]) children();
}

// Boss outline across the leg. Below the round (toward -Y, the bed) it is filled
// in at 45 degrees from the plate, so it prints as a corbel with no support. The
// same wedge is repeated above the round: folded, it fills the space up to the
// corbel of the next socket in the row, which belongs to the other trestle, and
// the two nest with boss_nest between them.
module boss_2d(round = true, lo = true, hi = true) {
    xp = plate_out - leg_off - 0.01;
    k = boss_r / sqrt(2);
    offset(r = -boss_fillet) offset(r = boss_fillet) {
        if (round) circle(r = boss_r);
        for (m = [if (lo) 0, if (hi) 1]) mirror([0, m])
            polygon([[-k, -k], [xp, -2*k - xp], [xp, 0], [0, 0]]);
    }
}

// A boss at Y, or only one of its wedges: with a chamfered mouth, running up into
// the shoulder and root block with no gap.
module boss_body(y, round = true, lo = true, hi = true) {
    intersection() {
        leg_frame(y, leg_cant) translate([0, 0, -socket_depth]) {
            linear_extrude(boss_ch, scale = boss_r/(boss_r - boss_ch))
                scale((boss_r - boss_ch)/boss_r) boss_2d(round, lo, hi);
            translate([0, 0, boss_ch])
                linear_extrude(socket_depth + leg_top - boss_ch) boss_2d(round, lo, hi);
        }
        translate([0, 0, a0_z]) along_y(trestle_len) trestle_env_2d();
    }
}

// Socket bore across the leg: round, with a flat-topped teardrop roof toward +Y.
module socket_2d() {
    r = leg_d/2 + socket_clear;
    k = r / sqrt(2);
    f = r * (sqrt(2) - 1);
    circle(r = r);
    polygon([[-k, k], [-f, r], [f, r], [k, k]]);
}

// Socket positions of a trestle: T1 has the first and third leg, T2 the others.
function t_ys(who) = who == "T1" ? [leg_y[0], leg_y[2]] : [leg_y[1], leg_y[3]];

// The plate is the same on both trestles, and a D like the seat: straight at the
// front, where it stands on the bed, and a quarter ellipse at the rear, from the
// bottom edge behind the last socket up to the shoulder.
module plate_trim() {
    z_sh = a0_z + t_top(plate_out) - shoulder_t;
    z_bot = a0_z - boss_top - boss_len;
    y0 = trestle_len - plate_round;
    rotate([90, 0, 90]) linear_extrude(200, center = true) difference() {
        translate([y0, z_bot - 1]) square([plate_round + 1, z_sh - z_bot + 1]);
        translate([y0, z_sh]) scale([plate_round, z_sh - z_bot]) circle(r = 1, $fn = 180);
    }
}

module trestle(who) {
    intersection() {
        difference() {
            union() {
                translate([0, 0, a0_z]) along_y(trestle_len) trestle_full_2d();
                if (cpl_on) translate([0, 0, a0_z]) along_y(cpl_len) cpl_fork_2d();
                if (lock_on) lock_fin();
                knuckles(a0_st, who, [0, a0_z], t_neck_ang, a0_cut)
                    translate([0, a0_z]) trestle_a0_2d();
                for (y = t_ys(who)) boss_body(y);
                // The ends of the row are filled the same way, as if the row went
                // on: T2 gets the upper wedge of a socket ahead of the first, T1
                // the corbel of a socket behind the last.
                if (who == "T2") boss_body(2*leg_y[0] - leg_y[1], false, false, true);
                if (who == "T1") boss_body(2*leg_y[3] - leg_y[2], false, true, false);
            }
            translate([0, -1, a0_z]) rotate([-90, 0, 0])
                cylinder(r = a0_bore, h = trestle_len + 2);
            plate_trim();
            for (y = t_ys(who)) leg_frame(y, leg_cant) {
                translate([0, 0, -socket_depth - 1])
                    linear_extrude(socket_depth + 1) socket_2d();
                // screw hole, a teardrop so that its roof prints without support
                translate([0, 0, -socket_depth/2]) rotate([0, 90, 0])
                    linear_extrude(plate_out + 1) hull() {
                        circle(d = screw_d, $fn = 24);
                        translate([0, screw_d/2*sqrt(2)]) circle(r = 0.01);
                    }
            }
        }
        // nothing below the bed or past the end of the trestle
        translate([-200, 0, -400]) cube([400, trestle_len, 800]);
    }
}

module leg(y, cant) {
    leg_frame(y, cant) translate([0, 0, -leg_len])
        cylinder(d = leg_d, h = leg_len);
}

// Foot cap in the frame of the leg end: origin at the centre of the rod's end
// face, rod along +Z. The sole is cut so that it lies flat on the ground when the
// stool is open; splay and cant are the leg's two leans.
module foot_local(splay, cant) {
    tilt = acos(cos(splay) * cos(cant));
    drop = foot_floor + foot_r * tan(tilt) + 1;
    difference() {
        translate([0, 0, -drop])
            cylinder(r1 = foot_r + foot_flare, r2 = leg_d/2 + foot_clear + 2*ew,
                     h = drop + foot_depth);
        cylinder(d = leg_d + 2*foot_clear, h = foot_depth + 1);
        // everything below the ground plane, expressed in the leg frame
        translate([0, 0, -foot_floor]) rotate([-cant, 0, 0]) rotate([0, splay, 0])
            translate([-100, -100, -200]) cube([200, 200, 200]);
    }
}

module foot(y, cant) {
    leg_frame(y, cant) translate([0, 0, -leg_len]) foot_local(leg_splay, cant);
}
