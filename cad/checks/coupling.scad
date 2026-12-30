// Section through the coupling, 3 mm above the bed, at wing angle wa, with the
// trestle where the coupling puts it. grow > 0 shows where two bodies come closer
// than 2 x grow. Driven by scripts/check.py; also useful to look at.
include <../model.scad>
wa = 0; grow = 0; pair = "";
t = cpl_ta(wa);
module sec(i) { offset(delta = grow) projection(cut = true) translate([0, 0, -3]) rotate([90, 0, 0]) body(i, wa, t); }
if (pair == "") { color("grey") sec(0); color("orange") sec(2); color("teal") sec(4); color("teal") sec(3); color("orange") sec(1); }
else intersection() { sec(pair[0]); sec(pair[1]); }
echo(str("CPL wa_e=", cpl_wa_e, " ta=", t));
