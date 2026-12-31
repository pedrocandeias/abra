#!/usr/bin/env python3
"""Linear static FEM of the three load-carrying bodies. Run from the repo root:

    python3 scripts/fem.py [voxel_mm]

Each body is exported from the CAD in the open pose, turned into a mesh of cubic
elements (voxels), and solved with CalculiX (the copy bundled with the FreeCAD
snap). This is a simulation, not a test: it assumes solid, isotropic material
and bonded, frictionless supports in place of real contact. Results go to
out/fem/ and are printed. See ARCHITECTURE.md for how to read them.
"""
import json, math, os, re, struct, subprocess, sys
import numpy as np
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out", "fem")
H = float(sys.argv[1]) if len(sys.argv) > 1 else 1.5   # voxel size, mm

# Assumed material: PETG, printed. Not measured on this printer.
E_MPA, NU = 2100.0, 0.38
# Assumed strengths, MPa: in the layer plane, in tension across layers, and in
# shear between layers. Typical figures for PETG, deliberately on the low side.
S_PLANE, S_ACROSS, S_SHEAR = 40.0, 20.0, 15.0
USER_KG = 100.0
W = USER_KG * 9.81


def params():
    r = subprocess.run(["openscad", "-o", os.path.join(OUT, "p.echo"),
                        os.path.join(ROOT, "cad/checks/fem_params.scad")],
                       capture_output=True, text=True)
    text = open(os.path.join(OUT, "p.echo")).read()
    body = re.search(r'FEM (\[.*\])', text).group(1)
    return dict(json.loads(body))


def export(name, i, wa, ta):
    out = os.path.join(OUT, name + ".stl")
    subprocess.run(["openscad", "--backend=manifold", "--export-format=binstl", "-o", out,
                    "-D", f"i={i}", "-D", f"wa={wa}", "-D", f"ta={ta}",
                    os.path.join(ROOT, "cad/checks/body.scad")],
                   capture_output=True, check=True)
    data = open(out, "rb").read()
    n = struct.unpack_from("<I", data, 80)[0]
    a = np.frombuffer(data, dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]),
                      count=n, offset=84)
    return a["v"].reshape(n, 3, 3).astype(float)


def voxelise(tri, h):
    """Boolean grid of voxels whose centre is inside the closed surface tri."""
    lo = tri.reshape(-1, 3).min(0) - h * 0.5137
    hi = tri.reshape(-1, 3).max(0) + h
    shape = np.ceil((hi - lo) / h).astype(int)
    cols, zs = [], []
    for t in tri:                       # rays along +Z through every column centre
        (x0, y0), (x1, y1), (x2, y2) = t[0, :2], t[1, :2], t[2, :2]
        det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(det) < 1e-12:
            continue
        i0 = max(0, int(math.floor((min(x0, x1, x2) - lo[0]) / h - 0.5)))
        i1 = min(shape[0] - 1, int(math.ceil((max(x0, x1, x2) - lo[0]) / h - 0.5)))
        j0 = max(0, int(math.floor((min(y0, y1, y2) - lo[1]) / h - 0.5)))
        j1 = min(shape[1] - 1, int(math.ceil((max(y0, y1, y2) - lo[1]) / h - 0.5)))
        if i1 < i0 or j1 < j0:
            continue
        ii, jj = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1), indexing="ij")
        px = lo[0] + (ii + 0.5) * h
        py = lo[1] + (jj + 0.5) * h
        a = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / det
        b = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / det
        c = 1 - a - b
        m = (a >= 0) & (b >= 0) & (c >= 0)
        if m.any():
            cols.append(ii[m] * shape[1] + jj[m])
            zs.append(a[m] * t[0, 2] + b[m] * t[1, 2] + c[m] * t[2, 2])
    cols, zs = np.concatenate(cols), np.concatenate(zs)
    order = np.lexsort((zs, cols))
    cols, zs = cols[order], zs[order]
    grid = np.zeros(shape, bool)
    start = np.flatnonzero(np.r_[True, cols[1:] != cols[:-1]])
    end = np.r_[start[1:], len(cols)]
    for s, e in zip(start, end):
        z = zs[s:e]
        if len(z) > 1:                  # drop duplicate hits on shared edges
            z = z[np.r_[True, np.diff(z) > 1e-6]]
        i, j = divmod(int(cols[s]), shape[1])
        for k in range(0, len(z) - 1, 2):
            k0 = int(math.ceil((z[k] - lo[2]) / h - 0.5))
            k1 = int(math.floor((z[k + 1] - lo[2]) / h - 0.5))
            if k1 >= k0:
                grid[i, j, k0:k1 + 1] = True
    lab, n = ndimage.label(grid)        # keep the one connected body
    if n > 1:
        sizes = ndimage.sum(grid, lab, range(1, n + 1))
        grid = lab == (1 + int(np.argmax(sizes)))
    return grid, lo


class Mesh:
    def __init__(self, grid, lo, h):
        self.h, self.lo, self.grid = h, lo, grid
        sx, sy, sz = grid.shape
        used = np.zeros((sx + 1, sy + 1, sz + 1), bool)
        I, J, K = np.nonzero(grid)
        self.vox = np.stack([I, J, K], 1)
        offs = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0),
                (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
        for o in offs:
            used[I + o[0], J + o[1], K + o[2]] = True
        nid = np.zeros(used.shape, np.int64)
        nid[used] = np.arange(1, used.sum() + 1)
        self.nid = nid
        gi = np.argwhere(used)
        self.xyz = lo + gi * h
        self.conn = np.stack([nid[I + o[0], J + o[1], K + o[2]] for o in offs], 1)
        self.centre = lo + (self.vox + 0.5) * h
        # nodes on a free top (+Z) face
        up = np.zeros(grid.shape, bool)
        up[:, :, :-1] = grid[:, :, 1:]
        top = grid & ~up
        It, Jt, Kt = np.nonzero(top)
        ids = np.unique(np.concatenate([nid[It + a, Jt + b, Kt + 1]
                                        for a in (0, 1) for b in (0, 1)]))
        self.top = ids

    def ids(self, mask):
        return np.flatnonzero(mask) + 1


def remote(mesh, nodes, point, force):
    """Nodal forces on `nodes` that are statically equivalent to `force` applied at
    `point`: f_i = a + b x r_i, the same field a rigid lever would deliver."""
    x = mesh.xyz[np.asarray(nodes) - 1]
    c = x.mean(0)
    r = x - c
    F = np.array(force, float)
    M = np.cross(np.array(point, float) - c, F)
    I = (r**2).sum() * np.eye(3) - r.T @ r
    b = np.linalg.solve(I, M)
    f = F / len(x) + np.cross(b, r)
    return [(int(q), d + 1, float(f[i, d])) for i, q in enumerate(nodes) for d in range(3)]


def write_inp(name, mesh, bcs, rigid, steps):
    """bcs: list of (node ids, dof first, dof last). steps: list of
    (label, list of (node id, dof, force))."""
    n = len(mesh.xyz)
    with open(os.path.join(OUT, name + ".inp"), "w") as f:
        f.write("*NODE, NSET=NALL\n")
        for i, p in enumerate(mesh.xyz, 1):
            f.write(f"{i},{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}\n")
        if rigid:
            f.write(f"{n+1},{rigid[1][0]:.4f},{rigid[1][1]:.4f},{rigid[1][2]:.4f}\n")
            f.write(f"{n+2},{rigid[1][0]:.4f},{rigid[1][1]:.4f},{rigid[1][2]:.4f}\n")
        f.write("*ELEMENT, TYPE=C3D8I, ELSET=EALL\n")
        for i, c in enumerate(mesh.conn, 1):
            f.write(f"{i}," + ",".join(map(str, c)) + "\n")
        f.write(f"*MATERIAL, NAME=PETG\n*ELASTIC\n{E_MPA},{NU}\n"
                "*SOLID SECTION, ELSET=EALL, MATERIAL=PETG\n")
        if rigid:
            f.write("*NSET, NSET=RIG\n")
            for k in range(0, len(rigid[0]), 12):
                f.write(",".join(map(str, rigid[0][k:k + 12])) + "\n")
            f.write(f"*RIGID BODY, NSET=RIG, REF NODE={n+1}, ROT NODE={n+2}\n")
        f.write("*BOUNDARY\n")
        for nodes, a, b in bcs:
            for q in nodes:
                f.write(f"{q},{a},{b}\n")
        for label, loads in steps:
            f.write("*STEP\n*STATIC\n*CLOAD, OP=NEW\n")
            for q, dof, val in loads:
                f.write(f"{n+1 if q == 'REF' else q},{dof},{val:.6f}\n")
            f.write("*NODE PRINT, NSET=NALL\nU\n*EL PRINT, ELSET=EALL\nS\n*END STEP\n")


def solve(names):
    runner = os.path.join(OUT, "run_ccx.py")
    open(runner, "w").write(
        "import subprocess, shutil, os\n"
        f"os.chdir({OUT!r})\n"
        "env = dict(os.environ, OMP_NUM_THREADS='8', CCX_NPROC_EQUATION_SOLVER='8')\n"
        f"for n in {names!r}:\n"
        "    # the direct solver (SPOOLES) rejects some meshes: fall back to the iterative one\n"
        "    for solver in ('', ', SOLVER=ITERATIVE CHOLESKY'):\n"
        "        if solver:\n"
        "            t = open(n + '.inp').read().replace('*STATIC\\n', '*STATIC' + solver + '\\n')\n"
        "            open(n + '.inp', 'w').write(t)\n"
        "        r = subprocess.run([shutil.which('ccx'), '-i', n], capture_output=True, text=True, env=env)\n"
        "        open(n + '.log', 'w').write(r.stdout + r.stderr)\n"
        "        if os.path.getsize(n + '.dat') > 1000: break\n")
    subprocess.run(["snap", "run", "freecad.cmd", runner], capture_output=True, text=True)


def read_dat(name, n_nodes, n_el):
    """Per step: displacements (n,3) and element-mean stresses (n_el,6)."""
    U, S, mode, rows = [], [], None, []

    def flush():
        nonlocal rows, mode
        if mode == "u":
            a = np.array(rows, float)
            u = np.zeros((n_nodes + 3, 3)); u[a[:, 0].astype(int)] = a[:, 1:4]
            U.append(u[1:n_nodes + 1])
        elif mode == "s":
            a = np.array(rows, float)
            s = np.zeros((n_el + 1, 6)); c = np.zeros(n_el + 1)
            np.add.at(s, a[:, 0].astype(int), a[:, 2:8]); np.add.at(c, a[:, 0].astype(int), 1)
            S.append(s[1:] / c[1:, None])
        rows, mode = [], None

    for line in open(os.path.join(OUT, name + ".dat")):
        if "displacements" in line:
            flush(); mode = "u"
        elif "stresses" in line:
            flush(); mode = "s"
        elif "S T E P" in line or "INCREMENT" in line:
            flush()
        elif line.strip() and mode:
            rows.append(line.split())
    flush()
    return U, S


def report(name, mesh, labels):
    U, S = read_dat(name, len(mesh.xyz), len(mesh.conn))
    out = []
    for label, u, s in zip(labels, U, S):
        vm = np.sqrt(0.5 * ((s[:, 0]-s[:, 1])**2 + (s[:, 1]-s[:, 2])**2 + (s[:, 2]-s[:, 0])**2)
                     + 3 * (s[:, 3]**2 + s[:, 4]**2 + s[:, 5]**2))
        # traction across the layers: normal (tension only) and shear on Y planes
        syy = s[:, 1]
        tau = np.sqrt(s[:, 3]**2 + s[:, 5]**2)
        k = int(np.argmax(vm)); ky = int(np.argmax(syy)); kt = int(np.argmax(tau))
        d = np.linalg.norm(u, axis=1); kd = int(np.argmax(d))
        r = dict(case=label, vm_max=float(vm[k]), vm_p999=float(np.percentile(vm, 99.9)),
                 vm_at=[round(float(v), 1) for v in mesh.centre[k]],
                 syy_max=float(syy[ky]), syy_p999=float(np.percentile(syy, 99.9)),
                 syy_at=[round(float(v), 1) for v in mesh.centre[ky]],
                 tau_max=float(tau[kt]), tau_p999=float(np.percentile(tau, 99.9)),
                 tau_at=[round(float(v), 1) for v in mesh.centre[kt]],
                 disp_max=float(d[kd]), disp_at=[round(float(v), 1) for v in mesh.xyz[kd]])
        out.append(r)
    # fields for scripts/fem_plots.py: per case, each voxel's stress as a share of
    # the assumed strength it comes closest to, at USER_KG (or at the stated force)
    util = [np.maximum.reduce([
        np.sqrt(0.5 * ((s[:, 0]-s[:, 1])**2 + (s[:, 1]-s[:, 2])**2 + (s[:, 2]-s[:, 0])**2)
                + 3 * (s[:, 3]**2 + s[:, 4]**2 + s[:, 5]**2)) / S_PLANE,
        np.maximum(s[:, 1], 0) / S_ACROSS,
        np.sqrt(s[:, 3]**2 + s[:, 5]**2) / S_SHEAR]) for s in S]
    np.savez_compressed(os.path.join(OUT, name + "_fields.npz"), vox=mesh.vox, lo=mesh.lo,
                        h=mesh.h, shape=mesh.grid.shape, util=np.array(util, np.float32),
                        cases=np.array(labels))
    return out


def rot_xz(p, c, a):
    """Rotate point(s) about the Y-parallel axis through c = (x, z); +a turns X to Z."""
    p = np.array(p, float)
    x, z = p[..., 0] - c[0], p[..., 2] - c[1]
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    q = p.copy()
    q[..., 0] = c[0] + x * ca - z * sa
    q[..., 2] = c[1] + x * sa + z * ca
    return q


def socket_nodes(mesh, top, axis, r, depth):
    """Nodes on the wall and floor of a socket: top = leg top, axis = unit vector
    down the leg."""
    v = mesh.xyz - top
    t = v @ axis
    rad = np.linalg.norm(v - np.outer(t, axis), axis=1)
    m = ((t > -0.9 * mesh.h) & (t < depth) & (rad < r + 0.9 * mesh.h))
    return mesh.ids(m)


def bore_nodes(mesh, c, r, toward):
    """Bore nodes around the Y-parallel axis through c = (x, z), on the half that
    bears when the pin pushes the part in direction toward = (x, z)."""
    dx, dz = mesh.xyz[:, 0] - c[0], mesh.xyz[:, 2] - c[1]
    rad = np.hypot(dx, dz)
    t = np.array(toward, float) / np.linalg.norm(toward)
    m = (rad < r + 0.9 * mesh.h) & ((dx * t[0] + dz * t[1]) > rad * math.cos(math.radians(75)))
    return mesh.ids(m)


def main():
    os.makedirs(OUT, exist_ok=True)
    P = params()
    jobs = {}

    # --- Wing (W2), open. Held by the pin and by its root against the skirt. ---
    mesh = Mesh(*voxelise(export("wing", 2, 0, 0), H), H)
    x, y, z = mesh.xyz.T
    pin = bore_nodes(mesh, P["wing_ax"], P["wk_bore"], (-1, 1))
    stop = mesh.ids((x < P["wing_x0"] + 0.75 * H)
                    & (z > P["wing_stop_z"][0] - 0.25 * H) & (z < P["wing_stop_z"][1]))
    top = np.zeros(len(x), bool); top[mesh.top - 1] = True
    seat = mesh.ids(top & (((x - P["saddle"][0]) / 45)**2 + ((y - P["saddle"][1]) / 70)**2 < 1))
    rim = mesh.ids(top & (x > 120) & (abs(y - 100) < 50))
    half = W / 2
    write_inp("wing", mesh, [(pin, 1, 1), (pin, 3, 3), (stop, 1, 1), (pin[:1], 2, 2)], None, [
        ("half the user on the scoop", [(q, 3, -half / len(seat)) for q in seat]),
        ("half the user on the outer rim", [(q, 3, -half / len(rim)) for q in rim])])
    jobs["wing"] = (mesh, ["half the user on the scoop", "half the user on the outer rim"],
                    dict(pin=len(pin), stop=len(stop), seat=len(seat), rim=len(rim)))

    # --- Trestle (T2), open. Held by its stop face and its knuckles; it carries
    # two legs, a quarter of the user each. ---
    a0 = (0, P["a0_z"]); ta = P["leg_splay"]
    mesh = Mesh(*voxelise(export("trestle", 4, 0, ta), H), H)
    x, y, z = mesh.xyz.T
    c = math.radians(P["leg_cant"])
    ends = []
    for ly in P["leg_ys"]:
        top_c = np.array([P["leg_off"], ly, P["a0_z"] - P["leg_top"]])
        ax_c = np.array([0, math.sin(c), -math.cos(c)])
        foot_c = top_c + ax_c * (P["leg_len"] + P["foot_floor"])
        top_o, foot_o = rot_xz(top_c, a0, ta), rot_xz(foot_c, a0, ta)
        ax_o = (foot_o - top_o) / np.linalg.norm(foot_o - top_o)
        ends.append((socket_nodes(mesh, top_o, ax_o, P["sock_r"], P["socket_depth"]), foot_o))
    topm = np.zeros(len(x), bool); topm[mesh.top - 1] = True
    stop = mesh.ids(topm & (z > P["stop_z"] - 0.75 * H)
                    & (x > P["stop_x"][0]) & (x < P["stop_x"][1]))
    pin = bore_nodes(mesh, a0, P["a0_bore"], (0, 1))
    quarter = W / 4
    both = lambda f: sum((remote(mesh, sk, ft, f) for sk, ft in ends), [])
    # the arc key holds the shoulder sideways; the knuckles' end faces hold it in Y
    cases = [("a quarter of the user on each leg", both((0, 0, quarter))),
             ("all of this side's load on the rear leg, half the user",
              remote(mesh, *ends[1], (0, 0, 2 * quarter))),
             ("100 N fore-aft at each foot", both((0, 100.0, 0)))]
    write_inp("trestle", mesh, [(stop, 3, 3), (stop, 1, 1), (pin, 1, 3)], None, cases)
    jobs["trestle"] = (mesh, [n for n, _ in cases],
                       dict(pin=len(pin), stop=len(stop), sockets=[len(e[0]) for e in ends],
                            feet=[[round(float(v)) for v in e[1]] for e in ends]))

    # --- Chassis. Held under the flanges, which rest on the trestles. Each wing
    # hangs half the user on its pin and levers against the skirt: the pin is
    # pulled outward and the skirt pushed inward by the same force. ---
    mesh = Mesh(*voxelise(export("chassis", 0, 0, 0), H), H)
    x, y, z = mesh.xyz.T
    fl = mesh.ids((z < -P["skirt_bot"] + 0.75 * H) & (abs(x) > P["ch_half"])
                  & (y < P["trestle_len"]))
    zs = P["wing_stop_z"]
    arm = P["saddle"][0] - P["wing_ax"][0]
    lever = (W / 2) * arm / (P["wing_ax"][1] - (zs[0] + zs[1]) / 2)
    loads = []
    for s in (-1, 1):
        pn = mesh.ids(np.hypot(x - s * P["wing_ax"][0], z - P["wing_ax"][1])
                      < P["wing_pin_r"] - 0.25 * H)
        sk = mesh.ids((s * x > P["ch_half"] - 0.75 * H) & (z > zs[0] - 0.25 * H) & (z < zs[1]))
        loads += [(q, 3, -(W / 2) / len(pn)) for q in pn]
        loads += [(q, 1, s * lever / len(pn)) for q in pn]
        loads += [(q, 1, -s * lever / len(sk)) for q in sk]
    write_inp("chassis", mesh, [(fl, 1, 3)], None, [("the user on both wings", loads)])
    jobs["chassis"] = (mesh, ["the user on both wings"],
                       dict(flange=len(fl), lever_N=round(lever)))

    solve(list(jobs))
    results = {}
    for name, (mesh, labels, sets) in jobs.items():
        print(f"{name}: {len(mesh.conn)} elements of {H} mm, {len(mesh.xyz)} nodes, sets {sets}")
        if not os.path.exists(os.path.join(OUT, name + ".dat")) \
                or os.path.getsize(os.path.join(OUT, name + ".dat")) < 1000:
            print("  solver produced no result; see", os.path.join(OUT, name + ".log"))
            continue
        results[name] = report(name, mesh, labels)
        for r in results[name]:
            print(f"  {r['case']}:")
            print(f"    von Mises  max {r['vm_max']:6.1f} MPa at {r['vm_at']}, 99.9 % under {r['vm_p999']:.1f}")
            print(f"    tension across layers  max {r['syy_max']:6.1f} MPa at {r['syy_at']}, 99.9 % under {r['syy_p999']:.1f}")
            print(f"    shear between layers   max {r['tau_max']:6.1f} MPa at {r['tau_at']}, 99.9 % under {r['tau_p999']:.1f}")
            print(f"    deflection max {r['disp_max']:.2f} mm at {r['disp_at']}")
            if "user" in r["case"]:
                # stress is linear in load: the user mass at which the 99.9 % level
                # (peaks at supports left out) reaches each assumed strength
                lim = min(S_PLANE / r["vm_p999"], S_ACROSS / max(r["syy_p999"], 1e-9),
                          S_SHEAR / max(r["tau_p999"], 1e-9))
                r["user_kg_at_limit"] = USER_KG * lim
                print(f"    reaches an assumed strength at about {USER_KG * lim:.0f} kg")
    json.dump(dict(voxel=H, E=E_MPA, nu=NU, user_kg=USER_KG, results=results,
                   strengths=dict(plane=S_PLANE, across=S_ACROSS, shear=S_SHEAR)),
              open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print("stress maps: python3 scripts/fem_plots.py")


if __name__ == "__main__":
    main()
