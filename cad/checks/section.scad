// One body cut by the plane Y = y0, as a 2D outline in (x, -z), for the drawings.
// Driven by scripts/drawing.py.
include <../model.scad>

i = 0; wa = 0; ta = -1; y0 = 79;

t = ta < 0 ? cpl_ta(wa) : ta;
projection(cut = true) translate([0, 0, -y0]) rotate([90, 0, 0]) body(i, wa, t);
