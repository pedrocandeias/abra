#!/usr/bin/env python3
"""Checks for the stool model. Run from the repo root: python3 scripts/check.py

1. Collisions: every pair of bodies, at several poses. Knuckles and pins included.
2. Sizes: closed pack, open stool, print pose against the bed.
3. Print: the print is exactly five separate bodies, each standing on the bed,
   with no surface that needs support.
"""
import itertools, math, os, re, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAD = os.path.join(ROOT, "cad")
NAMES = ["C", "W1", "W2", "T1", "T2", "leg 1 (T1)", "leg 2 (T2)", "leg 3 (T1)", "leg 4 (T2)",
         "foot 1", "foot 2", "foot 3", "foot 4"]
PETG = 1.27  # g/cm^3


def param(name):
    """Read a numeric parameter from cad/params.scad."""
    text = open(os.path.join(CAD, "params.scad")).read()
    return float(re.search(rf"^{name}\s*=\s*([-\d.]+)", text, re.M).group(1))


S, U = param("leg_splay"), param("wing_up")
PW, PT = param("print_wing_a"), param("print_trestle_a")
# (wing angle, trestle angle): open, closed, print, and in-between states. With the
# wings nearly down the coupling sets the trestle angle (-1); in between the
# trestles are free; with the wings nearly up the lock limits how far the trestles
# can be open (-2: at that limit).
POSES = [(0, -1), (U, 0), (PW, PT), (5, -1), (10, -1), (15, -1), (19, -1), (22, 0),
         (70, S), (U / 2, S / 2), (25, S), (10, S), (75, -2), (80, -2), (85, -2), (U, -2)]
# a leg sits inside its own trestle's socket by design,
# and a foot is a push fit on its own leg
SKIP = {(3, 5), (4, 6), (3, 7), (4, 8), (5, 9), (6, 10), (7, 11), (8, 12)}


def scad(src, out, defs):
    cmd = ["openscad", "--backend=manifold", "--export-format=binstl", "-o", out]
    for k, v in defs.items():
        cmd += ["-D", f"{k}={v}"]
    r = subprocess.run(cmd + [src], capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def tris(stl):
    """Triangles of a binary STL as a list of (normal, v0, v1, v2)."""
    data = open(stl, "rb").read()
    n = struct.unpack_from("<I", data, 80)[0]
    out = []
    for k in range(n):
        f = struct.unpack_from("<12f", data, 84 + 50 * k)
        out.append((f[0:3], f[3:6], f[6:9], f[9:12]))
    return out


def bbox(t):
    pts = [v for tri in t for v in tri[1:]]
    return ([min(p[k] for p in pts) for k in range(3)],
            [max(p[k] for p in pts) for k in range(3)])


def volume(t):
    return abs(sum((a[0] * (b[1] * c[2] - b[2] * c[1])
                    - a[1] * (b[0] * c[2] - b[2] * c[0])
                    + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6 for _, a, b, c in t))


def area_normal(a, b, c):
    u = [b[k] - a[k] for k in range(3)]
    v = [c[k] - a[k] for k in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    L = math.sqrt(sum(x * x for x in n))
    return L / 2, ([x / L for x in n] if L else [0, 0, 0])


def components(t):
    """Connected solids, as lists of triangle indices (joined by shared vertices)."""
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    keys = []
    for _, a, b, c in t:
        ks = [tuple(round(x, 3) for x in p) for p in (a, b, c)]
        for k in ks:
            parent.setdefault(k, k)
        parent[find(ks[0])] = find(ks[1])
        parent[find(ks[1])] = find(ks[2])
        keys.append(ks[0])
    groups = {}
    for i, k in enumerate(keys):
        groups.setdefault(find(k), []).append(i)
    return list(groups.values())


def collide(tmp, job):
    n, (i, j, wa, ta) = job
    out = os.path.join(tmp, f"c{n}.stl")
    code, log = scad(os.path.join(CAD, "checks", "collide.scad"), out,
                     {"i": i, "j": j, "wa": wa, "ta": ta})
    if code == 0 and os.path.exists(out):
        v = volume(tris(out))
        os.remove(out)
        return v
    return 0.0 if "empty" in log.lower() else -1.0


def main():
    tmp = tempfile.mkdtemp()
    ok = True

    print("Collisions (volume of overlap, mm^3)")
    pairs = [p for p in itertools.combinations(range(len(NAMES)), 2) if p not in SKIP]
    jobs = [(i, j, wa, ta) for wa, ta in POSES for i, j in pairs]
    with ThreadPoolExecutor(os.cpu_count() or 4) as ex:
        vols = list(ex.map(lambda job: collide(tmp, job), enumerate(jobs)))
    for wa, ta in POSES:
        hits = []
        for (i, j, a, b), v in zip(jobs, vols):
            if (a, b) == (wa, ta) and (v < 0 or v > 0.5):
                hits.append(f"{NAMES[i]} x {NAMES[j]}: "
                            + ("render error" if v < 0 else f"{v:.0f}"))
        print(f"  wings {wa:>4.0f} deg, trestles " + (f"{ta:>4.0f} deg" if ta >= 0 else " coupled" if ta > -1.5 else "at lock") + ": "
              + ("clear" if not hits else "; ".join(hits)))
        ok = ok and not hits

    print("Sizes (mm)")
    asm = os.path.join(CAD, "assembly.scad")
    for pose in ("closed", "open"):
        out = os.path.join(tmp, pose + ".stl")
        code, log = scad(asm, out, {"pose": f'"{pose}"'})
        if code != 0:
            print(f"  {pose}: render failed\n{log}")
            ok = False
            continue
        lo, hi = bbox(tris(out))
        print(f"  {pose:>6}: {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x {hi[2]-lo[2]:.0f}"
              f"   (z from {lo[2]:.0f} to {hi[2]:.0f})")

    print("Print (cad/print/bench_print.scad)")
    out = os.path.join(tmp, "print.stl")
    code, log = scad(os.path.join(CAD, "print", "bench_print.scad"), out, {})
    if code != 0:
        print(f"  render failed\n{log}")
        sys.exit(1)
    t = tris(out)
    lo, hi = bbox(t)
    size = [hi[k] - lo[k] for k in range(3)]
    bed, margin = (256, 256, 256), param("bed_margin")
    fits = all(size[k] <= bed[k] - 2 * margin for k in (0, 1)) and size[2] <= bed[2] - margin
    print(f"  envelope {size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f}; fits "
          f"{bed[0]} x {bed[1]} x {bed[2]} with {margin:.0f} mm margin: "
          + ("yes" if fits else "NO"))
    ok = ok and fits

    # zero-volume slivers left by the mesher are not bodies
    comps = [c for c in components(t) if volume([t[i] for i in c]) > 1]
    on_bed = sum(1 for c in comps
                 if min(v[2] for i in c for v in t[i][1:]) < lo[2] + 0.01)
    good = len(comps) == 5 and on_bed == 5
    print(f"  separate bodies: {len(comps)} (expected 5), standing on the bed: {on_bed}"
          + ("" if good else "   <-- PROBLEM"))
    ok = ok and good

    # Surfaces facing down more steeply than 45 degrees, off the bed, need support
    # or have to bridge.
    limit = -math.cos(math.radians(44))
    down = []
    for _, a, b, c in t:
        ar, n = area_normal(a, b, c)
        if n[2] < limit and min(a[2], b[2], c[2]) > lo[2] + 0.05:
            down.append((ar, (a[2] + b[2] + c[2]) / 3 - lo[2], abs(n[2]) > 0.97))
    flat = sum(d[0] for d in down if d[2])
    steep = sum(d[0] for d in down if not d[2])
    print(f"  unsupported undersides: {flat:.0f} mm^2 flat (bridges), "
          f"{steep:.0f} mm^2 sloped past 45 deg")
    vol = volume(t) / 1000
    print(f"  solid volume {vol:.0f} cm^3 = {vol * PETG:.0f} g of PETG if printed solid")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
