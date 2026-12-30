// Echoes the dimensions scripts/fem.py needs, so it never repeats a number.
include <../model.scad>
echo(str("FEM ", [
    ["wing_ax", wing_ax], ["wk_bore", wk_bore], ["wing_x0", ch_half + stop_gap],
    ["wing_stop_z", [-wing_t_root - wing_stop_h, wing_ax[1] - wk_cut]],
    ["saddle", [saddle_x[1], saddle_y[0]]], ["seat_r", seat_r],
    ["a0_z", a0_z], ["a0_bore", a0_bore], ["stop_z", -skirt_bot - stop_gap],
    ["stop_x", [skirt_in, flange_out]], ["skirt_bot", skirt_bot], ["ch_half", ch_half],
    ["leg_splay", leg_splay], ["leg_cant", leg_cant], ["leg_off", leg_off],
    ["leg_ys", t_ys("T2")], ["leg_top", leg_top], ["leg_len", leg_len],
    ["foot_floor", foot_floor], ["sock_r", leg_d/2 + socket_clear],
    ["socket_depth", socket_depth], ["wing_pin_r", wing_pin_d/2],
    ["trestle_len", trestle_len], ["seat_h", seat_h]
]));
