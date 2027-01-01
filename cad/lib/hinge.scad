// Print-in-place hinge building blocks for a hinge whose axis is parallel to Y
// and vertical on the printer. No dimensions here.
//
// A hinge is a list of stations along Y. Each station belongs to one body. A
// knuckle's underside is a 45 degree plane that rises away from its own body, so
// it prints without support and never bridges. Its top is flat, and flat tops are
// what the next knuckle's underside clears, at any hinge angle.

function _cum(v, i) = i <= 0 ? 0 : v[i-1] + _cum(v, i-1);

// stations(seq, lens, gaps) -> list of [body, y0, y1, starts_on_bed]
// gaps[i] is the gap above station i.
function stations(seq, lens, gaps) = [for (i = [0 : len(seq) - 1])
    let (y0 = _cum(lens, i) + _cum(gaps, i)) [seq[i], y0, y0 + lens[i], i == 0]];

// Lengths and gaps of a hinge with one thrust station per moving body: the gaps
// below and above the stations listed in `thrust` are gt instead of g, and those
// stations are longer by the difference, so every other station stays where it is.
function thrust_lens(lens, thrust, g, gt) = [for (i = [0 : len(lens) - 1])
    lens[i] + (len(search(i, thrust)) > 0 ? 2*(g - gt) : 0)];
function thrust_gaps(n, thrust, g, gt) = [for (i = [0 : n - 2])
    len(search(i, thrust)) > 0 || len(search(i + 1, thrust)) > 0 ? gt : g];

// Extrude the 2D child section from y0 to y1 and cut its underside to a plane
// that rises at 45 degrees away from direction dir (degrees, in the XZ section,
// seen from axis ax) and meets y0 at distance s0 from the axis.
module knuckle(ax, y0, y1, dir, s0, slope = true) {
    big = 400;
    intersection() {
        translate([0, y0, 0]) rotate([90, 0, 0]) mirror([0, 0, 1])
            linear_extrude(y1 - y0) children();
        if (slope)
            translate([ax[0] + s0*cos(dir), y0, ax[1] + s0*sin(dir)])
                rotate([0, -dir, 0]) rotate([0, 0, -45])
                    translate([-big, 0, -big]) cube(2*big);
    }
}

// All the knuckles of body `who` in station list st.
module knuckles(st, who, ax, dir, s0) {
    for (s = st) if (s[0] == who)
        knuckle(ax, s[1], s[2], dir, s0, !s[3]) children();
}
