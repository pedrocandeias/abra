// Shared helpers. No dimensions here.

// Rotate a 2D point counter-clockwise by a degrees.
function rot2(p, a) = [p[0]*cos(a) - p[1]*sin(a), p[0]*sin(a) + p[1]*cos(a)];

// Extrude a 2D section drawn as [x, z] along +Y from 0 to len.
module along_y(len) {
    translate([0, len, 0]) rotate([90, 0, 0]) linear_extrude(len) children();
}

// Rotate children about an axis parallel to Y through c = [x, z].
// Positive a turns +X toward +Z (counter-clockwise in the XZ section).
module rot_xz(c, a) {
    translate([c[0], 0, c[1]]) rotate([0, -a, 0]) translate([-c[0], 0, -c[1]])
        children();
}

// The D-shaped seat as a solid from far below up to Z = top: a circle of radius r
// centred at Y = cy, cut straight at Y = 0. The rim of the arc is rounded like a
// pebble: radius rt on its top edge (at Z = 0; none if rt = 0) and radius rb
// underneath, at depth tb (none if rb = 0). Everything deeper than tb is set back
// by rb, so the rim reads as a lip over the structure.
module d_solid(r, cy, d, rt, rb, tb, top = 0) {
    n = 16;
    prof = concat(
        [[0, -400], [r - rb, -400]],
        rb > 0 ? [for (i = [0:n]) let (a = -90 + 90*i/n)
            [r - rb + rb*cos(a), -tb + rb + rb*sin(a)]] : [],
        rt > 0 ? [for (i = [0:n]) let (a = 90*i/n)
            [r - rt + rt*cos(a), -rt + rt*sin(a)]] : [[r, top]],
        [[0, top]]);
    intersection() {
        translate([0, cy, 0]) rotate_extrude($fn = 180) polygon(prof);
        translate([-r, 0, -400]) cube([2*r, d, 400 + top + 1]);
    }
}

// The seat clip for the chassis and the wings. The underside of the rim follows
// the plane z = -tb - slope*(x - x0), so that the rounding reaches the underside
// of a tapered wing all the way round (slope = 0 for a flat underside). The
// straight edge stands on the bed and keeps a 45 degree chamfer ch on top.
module d_clip(r, cy, d, ch, rt, rb, tb, slope = 0, x0 = 0) {
    difference() {
        intersection() {
            d_solid(r, cy, d, rt, 0, 0);
            multmatrix([[1, 0, 0, 0], [0, 1, 0, 0], [-slope, 0, 1, slope*x0], [0, 0, 0, 1]])
                d_solid(r, cy, d, 0, rb, tb, 100);
        }
        translate([-r, 0, 0]) rotate([0, 90, 0]) linear_extrude(2*r)
            polygon([[-0.01, -0.01], [ch, -0.01], [-0.01, ch]]);
    }
}

// Round a 2D section: outside corners with radius rv, inside corners filled with
// radius rc. Sections are extruded along the print's vertical, so this never adds
// an overhang.
module round2d(rv, rc) {
    offset(r = rv) offset(r = -rv - rc) offset(r = rc) children();
}

// Smooth step from 0 at t = 0 to 1 at t = 1, clamped.
function smooth(t) = let (u = min(1, max(0, t))) u*u*(3 - 2*u);

// A solid whose underside is the height field z = f(x, y) (given as a matrix
// zs[i][j] over xs[i], ys[j]) and whose top is flat at z = top. Used as a cutter.
module field_cutter(xs, ys, zs, top) {
    nx = len(xs) - 1; ny = len(ys) - 1; n = (nx + 1)*(ny + 1);
    function id(i, j) = i*(ny + 1) + j;
    pts = concat(
        [for (i = [0:nx], j = [0:ny]) [xs[i], ys[j], zs[i][j]]],
        [for (i = [0:nx], j = [0:ny]) [xs[i], ys[j], top]]);
    faces = concat(
        [for (i = [0:nx-1], j = [0:ny-1]) [id(i,j), id(i+1,j), id(i+1,j+1)]],
        [for (i = [0:nx-1], j = [0:ny-1]) [id(i,j), id(i+1,j+1), id(i,j+1)]],
        [for (i = [0:nx-1], j = [0:ny-1])
            [n+id(i,j), n+id(i,j+1), n+id(i+1,j+1), n+id(i+1,j)]],
        [for (i = [0:nx-1]) [id(i,0), n+id(i,0), n+id(i+1,0), id(i+1,0)]],
        [for (i = [0:nx-1]) [id(i+1,ny), n+id(i+1,ny), n+id(i,ny), id(i,ny)]],
        [for (j = [0:ny-1]) [id(0,j+1), n+id(0,j+1), n+id(0,j), id(0,j)]],
        [for (j = [0:ny-1]) [id(nx,j), n+id(nx,j), n+id(nx,j+1), id(nx,j+1)]]);
    polyhedron(pts, faces, convexity = 4);
}
