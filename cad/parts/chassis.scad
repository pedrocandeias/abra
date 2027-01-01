// C: the fixed spine body. Wings and trestles all stop against it, and it owns
// the three pins. Included by model.scad.

module chassis_2d() {
    difference() {
        round2d(sec_rv, sec_rc) chassis_raw_2d();
        translate([0, a0_z]) circle(r = a0_cut);
    }
}

module chassis_raw_2d() {
    // the channel between the skirts is solid down to the pin axis; the hinge
    // itself is cut out of it afterwards (the trestles only occupy what is below)
    translate([-skirt_in - 1, a0_z + hinge_clear_r])
        square([2*skirt_in + 2, -wing_t_root - a0_z - hinge_clear_r + 1]);
    top_half = ch_half - groove - groove_clear;
    // top bar between the two fold grooves
    translate([-top_half, -groove]) square([2*top_half, groove]);
    // lower bar, full width, up to the wing seams
    translate([-ch_half, -wing_t_root]) square([2*ch_half, wing_t_root - groove]);
    for (s = [-1, 1]) scale([s, 1]) {
        // skirt: wing stop on its outer face
        translate([skirt_in, -skirt_bot]) square([skirt_w, skirt_bot - groove]);
    }
}

// Flange under each skirt: the trestle stop bears on its bottom face.
module chassis_flange_2d() {
    round2d(sec_rv, sec_rc) {
        chassis_raw_2d();
        for (s = [-1, 1]) scale([s, 1])
            translate([skirt_in, -skirt_bot]) square([flange_out - skirt_in, flange_t]);
    }
    // the key is added after the rounding, so no fillet eats into its clearance
    for (s = [-1, 1]) scale([s, 1]) translate([0, a0_z]) round2d(1, 0) key_2d(0, 0);
}

// The arc key's ridge, relative to A0, for the right side. grow widens it by a
// clearance; up extends it upward (for cutting the groove).
module key_2d(grow, up) {
    zf = -skirt_bot - a0_z;
    intersection() {
        difference() {
            circle(r = key_r + key_w/2 + grow, $fn = 180);
            circle(r = key_r - key_w/2 - grow, $fn = 180);
        }
        translate([0, zf - key_d - grow]) square([key_r + key_w, key_d + grow + 1 + up]);
    }
}

// Section that runs the full length: clear of both wing hinges.
module chassis_full_2d() {
    difference() {
        chassis_2d();
        for (s = [-1, 1]) translate([s*wing_ax[0], wing_ax[1]]) circle(r = wk_cut);
    }
}

// Knuckle at a wing hinge, drawn for A2.
module chassis_wk_2d() {
    intersection() { chassis_2d(); translate(wing_ax) circle(r = wk_cut); }
    translate(wing_ax) circle(r = wk_r);
}

// Knuckle at A0, with its lug up to the bar.
module chassis_a0_2d() {
    translate([0, a0_z]) circle(r = a0_r);
    translate([-a0_r/2, a0_z]) square([a0_r, a0_s0_C + 1]);
}

// Plan outline of the flanges: full width, then a rounded end.
module flange_plan_2d() {
    w = flange_out + 1 - ch_half + 1;
    translate([-ch_half, 0]) square([2*ch_half, trestle_len]);
    for (s = [-1, 1]) scale([s, 1]) {
        square([flange_out + 1, trestle_len - flange_end]);
        translate([ch_half - 1, trestle_len - flange_end])
            scale([w, flange_end]) circle(r = 1, $fn = 120);
    }
}

module chassis() {
    difference() {
        chassis_solid();
        if (cpl_on) for (s = [-1, 1]) scale([s, 1, 1]) cpl_window();
        if (lock_on) for (s = [-1, 1]) scale([s, 1, 1]) lock_window();
    }
    // with the coupling the first A0 station has no chassis knuckle, only a foot
    // under the pin, clear of both forks
    if (cpl_on) translate([0, 0, a0_z]) along_y(kn_first) intersection() {
        circle(r = a0_r);
        polygon([[0, 0], for (b = [cpl_foot_arc[0] : 5 : cpl_foot_arc[1]]) 2*a0_r*[cos(b), sin(b)]]);
    }
}

module chassis_solid() {
    intersection() {
        union() {
            along_y(seat_d) chassis_full_2d();
            intersection() {
                along_y(trestle_len) difference() {
                    chassis_flange_2d();
                    for (s = [-1, 1]) translate([s*wing_ax[0], wing_ax[1]])
                        circle(r = wk_cut);
                    translate([0, a0_z]) circle(r = a0_cut);
                }
                translate([0, 0, -100]) linear_extrude(200) flange_plan_2d();
            }
            knuckles(a0_st, "C", [0, a0_z], 90, a0_s0_C) chassis_a0_2d();
            translate([0, 0, a0_z]) rotate([-90, 0, 0])
                cylinder(d = pin_d, h = a0_len);
            for (s = [-1, 1]) scale([s, 1, 1]) {
                knuckles(wk_st, "C", wing_ax, 180, wk_cut) chassis_wk_2d();
                translate([wing_ax[0], 0, wing_ax[1]]) rotate([-90, 0, 0])
                    cylinder(d = wing_pin_d, h = wing_hinge_len);
            }
        }
        d_clip(seat_r, seat_cy, seat_d, edge_r, rim_rt, rim_rb, wing_t_root);
    }
}
