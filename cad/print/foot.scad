// One foot cap, sole on the bed. Print four; they are identical, because a cap can
// turn on its rod:
//   openscad -o out/foot.stl cad/print/foot.scad
include <../model.scad>

// Undo the leg's lean so the sole is flat, then lift it onto Z = 0.
rotate([0, -leg_splay, 0]) rotate([leg_cant, 0, 0])
    translate([0, 0, foot_floor]) foot_local(leg_splay, leg_cant);
