// The stool at mini_scale, in its print pose, to try the mechanism on a 0.4 mm
// nozzle with 0.2 mm layers. Same five bodies and captive pins, no supports.
// The hinge clearances are set in real millimetres by mini_clear_r and
// mini_clear_ax and mini_thrust_ax (params.scad), for example -D mini_clear_r=0.25.
include <../model.scad>
hinge_clear_r  = mini_clear_r / mini_scale;
hinge_clear_ax = mini_clear_ax / mini_scale;
thrust_ax      = mini_thrust_ax / mini_scale;
scale(mini_scale) print_pose();
