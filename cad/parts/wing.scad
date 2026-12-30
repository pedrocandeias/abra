// W2: right seat half, drawn open (flat). W1 is its mirror in X.
// Hinges on A2 = wing_ax and folds up. Its root and stop rib bear on the chassis
// skirt. Included by model.scad.

module wing_2d() {
    x0 = ch_half + stop_gap;
    xr = x0 + wing_rib_w;
    round2d(sec_rv, sec_rc) polygon([
        [x0, 0], [seat_r + 5, 0], [seat_r + 5, -wing_t_tip],
        [xr, -wing_t_root], [xr, -wing_t_root - wing_stop_h],
        [x0, -wing_t_root - wing_stop_h]
    ]);
}

module wing_full_2d() {
    difference() { wing_2d(); translate(wing_ax) circle(r = wk_cut); }
}

module wing_wk_2d() {
    intersection() { wing_2d(); translate(wing_ax) circle(r = wk_cut); }
    translate(wing_ax) circle(r = wk_r);
}

// Hand slot: a hole through the wing with half-round ends. The one toward +Y is
// the top in the print pose. The crown of that arch is steeper than 45 degrees
// over about 20 mm; it is the one accepted overhang besides the socket roofs.
module hand_slot() {
    xm = (slot_x[0] + slot_x[1]) / 2;
    w = slot_x[1] - slot_x[0];
    translate([0, 0, -50]) linear_extrude(100) hull() {
        translate([xm, slot_y[0] + w/2]) circle(d = w);
        translate([xm, slot_y[1]]) circle(d = w);
    }
}

// Saddle scoop, as a cutter over the whole wing.
function saddle_z(x, y) = -saddle_depth
    * (x < saddle_x[1]
        ? smooth((x - saddle_x[0]) / (saddle_x[1] - saddle_x[0]))
        : 1 - smooth((x - saddle_x[1]) / (saddle_x[2] - saddle_x[1])))
    * (y < saddle_y[0]
        ? saddle_front + (1 - saddle_front) * smooth(y / saddle_y[0])
        : 1 - smooth((y - saddle_y[0]) / (saddle_y[1] - saddle_y[0])));

module saddle_cut() {
    xs = [for (i = [0:48]) saddle_x[0] + i*(seat_r + 2 - saddle_x[0])/48];
    ys = [for (j = [0:64]) -2 + j*(seat_d + 4)/64];
    field_cutter(xs, ys, [for (x = xs) [for (y = ys) saddle_z(x, max(0, y))]], 5);
}

module wing() {
    difference() {
        intersection() {
            union() {
                along_y(seat_d) wing_full_2d();
                knuckles(wk_st, "W", wing_ax, 0, wk_cut) wing_wk_2d();
                if (cpl_on) cpl_wing();
            }
            // the rim's underside follows the tapered underside of the wing
            d_clip(seat_r, seat_cy, seat_d, edge_ch, rim_rt, rim_rb, wing_t_root,
                   -(wing_t_root - wing_t_tip)
                       / (seat_r - ch_half - stop_gap - wing_rib_w),
                   ch_half + stop_gap + wing_rib_w);
        }
        translate([wing_ax[0], -1, wing_ax[1]]) rotate([-90, 0, 0])
            cylinder(r = wk_bore, h = seat_d + 2);
        hand_slot();
        saddle_cut();
    }
}
