// Hinge test coupon: the bottom coupon_h of the spine with all three hinges, cut
// short on every side. Print it before the stool and check that the wings and
// both trestles break free and swing. To try another clearance:
//   openscad -D hinge_clear_r=0.4 -o out/coupon_04.stl cad/print/coupon_hinge.scad
include <../model.scad>
intersection() {
    print_pose();
    translate([-45, -48, 0]) cube([90, 98, coupon_h]);
}
