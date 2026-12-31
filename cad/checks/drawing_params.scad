// Echoes the dimensions scripts/drawing.py prints on the sheets.
include <../model.scad>
echo(str("DWG ", [
    ["seat_r", seat_r], ["seat_d", seat_d], ["seat_h", seat_h], ["ch_half", ch_half],
    ["wing_ax", wing_ax], ["wing_pin_d", wing_pin_d], ["wing_kn_d", wing_kn_d],
    ["a0_z", a0_z], ["pin_d", pin_d], ["kn_d", kn_d], ["leg_splay", leg_splay],
    ["leg_d", leg_d], ["leg_len", leg_len], ["leg_y", leg_y], ["leg_top", leg_top],
    ["socket_depth", socket_depth], ["socket_clear", socket_clear],
    ["wing_t_root", wing_t_root], ["wing_t_tip", wing_t_tip], ["saddle_depth", saddle_depth],
    ["slot_r", slot_r], ["slot_w", slot_w], ["slot_len", slot_len], ["slot_cy", slot_cy],
    ["seat_cy", seat_cy], ["skirt_bot", skirt_bot], ["flange_out", flange_out],
    ["trestle_len", trestle_len], ["foot_depth", foot_depth], ["foot_floor", foot_floor],
    ["screw_d", screw_d], ["hinge_clear_r", hinge_clear_r], ["hinge_clear_ax", hinge_clear_ax],
    ["ew", ew], ["lh", lh], ["bed", bed], ["print_wing_a", print_wing_a],
    ["print_trestle_a", print_trestle_a], ["edge_r", edge_r], ["rim_rt", rim_rt]
]));
