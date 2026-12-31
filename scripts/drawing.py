#!/usr/bin/env python3
"""The technical drawing: four A3 sheets, as HTML and PDF, in Portuguese and English.

    python3 scripts/drawing.py [--keep]

Everything is taken from the model: the views are orthographic line pictures of
the STL files (Blender Freestyle, scripts/blender_lines.py), the sections are
cut by OpenSCAD (cad/checks/section.scad), and the figures on the dimension
lines come from cad/params.scad (cad/checks/drawing_params.scad) or are measured
on the exported meshes. Output: docs/drawing/abra-desenho-tecnico.pdf and
abra-technical-drawing.pdf, with the pictures they use beside them. --keep
reuses the pictures of the last run."""
import base64, datetime, html, json, math, os, re, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import render_hq as R

OUT = os.path.join(R.ROOT, "docs", "drawing")
WORK = os.path.join(R.ROOT, "out", "dwg")
FILL = {"printed": "#ffffff", "legs": "#efe4d0", "feet": "#d5d7d8"}
# section fills, per body: chassis, wings, trestles, leg, foot
SEC = {0: "#8d979c", 1: "#ffb38f", 2: "#ffb38f", 3: "#f6d58a", 4: "#f6d58a", 6: "#e6d3b0", 10: "#b9bdc0"}
INK = "#171c1e"
PX = 8   # pixels per paper millimetre in the line pictures

T = {
 "pt": dict(file="abra-desenho-tecnico", lang="pt-PT", title="ABRA, banco dobrável",
    doc="Desenho técnico", sheet="Folha", scale="Escala", date="Data", units="Cotas em mm",
    status="Modelo digital, ainda não impresso. Folgas por calibrar.", proj="Projeção: 1.º diedro",
    s1="Conjunto aberto", s2="Fechado e posição de impressão", s3="Cortes pela lombada", s4="Peças e montagem",
    front="Vista de frente", side="Vista lateral", top="Vista de cima", closed="Fechado", printp="Posição de impressão, na mesa",
    printtop="Vista de cima da mesa", printfront="Vista de frente", bed="mesa 256 × 256",
    secopen="Corte A–A, aberto (Y = 79)", secclosed="Corte A–A, fechado", ground="chão",
    legend=["Lombada", "Abas", "Suportes das pernas", "Perna (madeira)", "Pé"],
    wingpin="pino da aba", legpin="pino dos suportes", seam="eixos das abas",
    parts="Lista de peças", pcols=["N.º", "Peça", "Qt.", "Material", "Notas"],
    prow=[["1", "Conjunto articulado: lombada, 2 abas, 2 suportes das pernas", "1", "PETG", "Uma impressão, sem suportes, pinos cativos"],
          ["2", "Perna", "4", "Varão de madeira Ø{leg_d}", "Comprimento {leg_len}, cortes a direito"],
          ["3", "Pé", "4", "PETG ou TPU", "Impressos à parte, entram à pressão"],
          ["4", "Parafuso para madeira Ø4 × 16", "4", "Aço", "Um por perna, através do suporte"]],
    printset="Impressão", prset=[["Impressora de referência", "Bambu Lab A1, 256 × 256 × 256"], ["Bico (nozzle)", "0,8 mm"],
          ["Largura de extrusão", "{ew} mm"], ["Altura de camada", "{lh} mm"], ["Volume ocupado", "{env}"],
          ["Folga radial das dobradiças", "{hinge_clear_r} mm"], ["Folga axial das dobradiças", "{hinge_clear_ax} mm"],
          ["Folga radial do encaixe da perna", "{socket_clear} mm"]],
    legdraw="Perna, 4 iguais", assembly="Montagem",
    steps=["Imprimir o provete das dobradiças e acertar as folgas.", "Imprimir o conjunto na posição indicada, sem suportes.",
           "Soltar as dobradiças: abrir e fechar as abas e os suportes.", "Cortar quatro pernas com {leg_len} mm.",
           "Introduzir cada perna no encaixe ({socket_depth} mm) e fixar com um parafuso.", "Colocar os quatro pés."],
    notes="Notas", note=["As pernas abrem {leg_splay}° para cada lado.", "Todos os eixos de rotação são paralelos à lombada.",
           "Dimensões de fonte: cad/params.scad."],
    slot="pega", iso="Perspetiva", detail="Pormenor das dobradiças", clear="folga radial"),
 "en": dict(file="abra-technical-drawing", lang="en-GB", title="ABRA, folding stool",
    doc="Technical drawing", sheet="Sheet", scale="Scale", date="Date", units="Dimensions in mm",
    status="Digital model, not yet printed. Clearances not calibrated.", proj="Projection: first angle",
    s1="Assembly, open", s2="Folded and print pose", s3="Sections through the spine", s4="Parts and assembly",
    front="Front view", side="Side view", top="Top view", closed="Folded", printp="Print pose, on the bed",
    printtop="Bed seen from above", printfront="Front view", bed="bed 256 × 256",
    secopen="Section A–A, open (Y = 79)", secclosed="Section A–A, folded", ground="ground",
    legend=["Spine", "Wings", "Leg carriers", "Leg (wood)", "Foot"],
    wingpin="wing pin", legpin="carrier pin", seam="wing axes",
    parts="Parts list", pcols=["No.", "Part", "Qty", "Material", "Notes"],
    prow=[["1", "Articulated assembly: spine, 2 wings, 2 leg carriers", "1", "PETG", "One print, no supports, captive pins"],
          ["2", "Leg", "4", "Wood rod Ø{leg_d}", "Length {leg_len}, cut square"],
          ["3", "Foot", "4", "PETG or TPU", "Printed separately, push fit"],
          ["4", "Wood screw Ø4 × 16", "4", "Steel", "One per leg, through the carrier"]],
    printset="Printing", prset=[["Reference printer", "Bambu Lab A1, 256 × 256 × 256"], ["Nozzle", "0.8 mm"],
          ["Extrusion width", "{ew} mm"], ["Layer height", "{lh} mm"], ["Volume used", "{env}"],
          ["Hinge clearance, radial", "{hinge_clear_r} mm"], ["Hinge clearance, axial", "{hinge_clear_ax} mm"],
          ["Leg socket clearance, radial", "{socket_clear} mm"]],
    legdraw="Leg, 4 alike", assembly="Assembly",
    steps=["Print the hinge coupon and settle the clearances.", "Print the assembly in the pose shown, without supports.",
           "Free the hinges: open and close the wings and the carriers.", "Cut four legs of {leg_len} mm.",
           "Push each leg into its socket ({socket_depth} mm) and fix it with one screw.", "Fit the four feet."],
    notes="Notes", note=["The legs open {leg_splay}° to each side.", "All rotation axes are parallel to the spine.",
           "Source of dimensions: cad/params.scad."],
    slot="hand slot", iso="Perspective", detail="Detail of the hinges", clear="radial clearance"),
}


def params():
    f = os.path.join(WORK, "p.echo")
    subprocess.run(["openscad", "-o", f, os.path.join(R.ROOT, "cad/checks/drawing_params.scad")],
                   capture_output=True, check=True)
    return dict(json.loads(re.search(r"DWG (\[.*\])", open(f).read()).group(1)))


def bbox(path):
    d = open(path, "rb").read()
    n = struct.unpack_from("<I", d, 80)[0]
    v = np.frombuffer(d, dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]),
                      count=n, offset=84)["v"].reshape(-1, 3)
    return v.min(0).astype(float), v.max(0).astype(float)


def section(i, wa, y0):
    """SVG path data of body i cut at Y = y0."""
    f = os.path.join(WORK, f"sec_{i}_{wa}.svg")
    subprocess.run(["openscad", "--backend=manifold", "-D", f"i={i}", "-D", f"wa={wa}", "-D", f"y0={y0}",
                    "-o", f, os.path.join(R.ROOT, "cad/checks/section.scad")], capture_output=True, check=True)
    m = re.search(r'<path d="([^"]+)"', open(f).read(), re.S)
    return " ".join(m.group(1).split()) if m else ""


class View:
    """A picture placed on a sheet: model window (u0, u1, v0, v1) in mm, drawn at
    1:den with its top-left corner at (x, y) on the paper."""
    def __init__(self, name, files, direction, window, den, x, y):
        self.name, self.files, self.dir, self.win, self.den, self.x, self.y = \
            name, files, direction, window, den, x, y
        self.w, self.h = (window[1] - window[0]) / den, (window[3] - window[2]) / den
        self.png = os.path.join(WORK, name + ".png")

    def job(self):
        return dict(files=[[f, FILL.get(p, "#ffffff")] for p, f in self.files.items()], dir=self.dir,
                    window=[float(w) for w in self.win], px_per_mm=PX / self.den, paper_px=PX, out=self.png)

    def X(self, u): return self.x + (u - self.win[0]) / self.den
    def Y(self, v): return self.y + (self.win[3] - v) / self.den

    def svg(self):
        b = base64.b64encode(open(self.png, "rb").read()).decode()
        return (f'<image x="{self.x:.2f}" y="{self.y:.2f}" width="{self.w:.2f}" height="{self.h:.2f}" '
                f'href="data:image/png;base64,{b}"/>')


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".") if abs(v - round(v)) > 0.04 else str(round(v))


def arrow(x, y, ang):
    a = math.radians(ang); L, W = 2.2, 0.55
    p = [(x, y), (x - L*math.cos(a) + W*math.sin(a), y - L*math.sin(a) - W*math.cos(a)),
         (x - L*math.cos(a) - W*math.sin(a), y - L*math.sin(a) + W*math.cos(a))]
    return '<polygon class="ah" points="' + " ".join(f"{a:.2f},{b:.2f}" for a, b in p) + '"/>'


def dim_h(x1, x2, y, at, text):
    """Horizontal dimension between paper x1 and x2, measured at height y, line at `at`."""
    s = 1 if at > y else -1
    return (f'<path class="dl" d="M{x1:.2f} {y + s:.2f}V{at + s*1.5:.2f}M{x2:.2f} {y + s:.2f}V{at + s*1.5:.2f}'
            f'M{x1:.2f} {at:.2f}H{x2:.2f}"/>' + arrow(x1, at, 180) + arrow(x2, at, 0)
            + f'<text class="dt" x="{(x1 + x2)/2:.2f}" y="{at - 1:.2f}" text-anchor="middle">{text}</text>')


def dim_v(y1, y2, x, at, text):
    s = 1 if at > x else -1
    ym = (y1 + y2) / 2
    return (f'<path class="dl" d="M{x + s:.2f} {y1:.2f}H{at + s*1.5:.2f}M{x + s:.2f} {y2:.2f}H{at + s*1.5:.2f}'
            f'M{at:.2f} {y1:.2f}V{y2:.2f}"/>' + arrow(at, y1, -90) + arrow(at, y2, 90)
            + f'<text class="dt" x="{at - 1:.2f}" y="{ym:.2f}" text-anchor="middle" '
              f'transform="rotate(-90 {at - 1:.2f} {ym:.2f})">{text}</text>')


def leader(x, y, tx, ty, text, anchor="start"):
    return (f'<path class="dl" d="M{x:.2f} {y:.2f}L{tx:.2f} {ty:.2f}"/><circle class="ah" cx="{x:.2f}" cy="{y:.2f}" r="0.5"/>'
            f'<text class="dt" x="{tx + (1 if anchor == "start" else -1):.2f}" y="{ty + 1:.2f}" text-anchor="{anchor}">{text}</text>')


def label(v, text, drop=14, side=False):
    """A view's caption: under it, below its dimension line, or beside its foot."""
    x, y = (v.x + v.w + 8, v.y + v.h - 2) if side else (v.x, v.y + v.h + drop)
    return f'<text class="vt" x="{x:.2f}" y="{y:.2f}">{html.escape(text)} (1:{v.den})</text>'


def frame(t, n, title, scale, body):
    today = datetime.date.today().isoformat()
    return f'''<section class="sheet"><svg viewBox="0 0 420 297" xmlns="http://www.w3.org/2000/svg">
<rect class="fr" x="10" y="10" width="400" height="277"/>
{body}
<g class="tb"><rect x="270" y="255" width="140" height="32"/><path d="M270 268H410M270 277H410M340 268V287M375 277V287"/>
<image x="273" y="257.3" width="32" height="8.4" href="../logo/abra.svg"/>
<text class="t1" x="309" y="261">{html.escape(t["title"])}</text><text class="t2" x="309" y="265.6">{html.escape(t["doc"])}: {html.escape(title)}</text>
<text class="t3" x="272" y="273.8">{html.escape(t["status"])}</text>
<text class="t3" x="272" y="283">{html.escape(t["units"])} · {html.escape(t["proj"])}</text>
<text class="t3" x="342" y="283">{t["scale"]} {scale}</text>
<text class="t3" x="377" y="283">{t["sheet"]} {n}/4 · {today}</text>
<text class="t3" x="342" y="273.8">github.com/pedrocandeias/abra</text></g>
</svg></section>'''


def table(x, y, widths, rows, head=None, rh=6.2):
    out, yy = [], y
    for r, row in enumerate(([head] if head else []) + rows):
        xx = x
        cls = "th" if head and r == 0 else "td"
        for wd, cell in zip(widths, row):
            out.append(f'<text class="{cls}" x="{xx + 1.5:.2f}" y="{yy + rh - 1.9:.2f}">{html.escape(str(cell))}</text>')
            xx += wd
        yy += rh
        out.append(f'<path class="tl" d="M{x} {yy:.2f}H{x + sum(widths)}"/>')
    out.append(f'<path class="tl" d="M{x} {y}H{x + sum(widths)}"/>')
    return "".join(out), yy


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
    keep = "--keep" in sys.argv
    P = params()
    op, cl = R.export("open"), R.export("closed")
    pr = os.path.join(WORK, "print.stl")
    subprocess.run(["openscad", "--backend=manifold", "--export-format=binstl", "-o", pr,
                    os.path.join(R.ROOT, "cad/print/bench_print.scad")], check=True, capture_output=True)
    lo, hi = bbox(pr)
    env = hi - lo
    clo = np.min([bbox(f)[0] for f in cl.values()], 0); chi = np.max([bbox(f)[1] for f in cl.values()], 0)
    flo = np.min([bbox(f)[0] for f in op.values()], 0); fhi = np.max([bbox(f)[1] for f in op.values()], 0)
    ftlo, fthi = bbox(op["feet"])
    H, D, Rr = P["seat_h"], P["seat_d"], P["seat_r"]

    # ---- sheet 1: open, 1:3 ----
    v_f = View("open_front", op, "front", [-180, 180, -450, 12], 3, 42, 32)
    v_s = View("open_side", op, "right", [-20, 265, -450, 12], 3, 185, 32)
    v_t = View("open_top", op, "top", [-180, 180, -8, 253], 3, 286, 30)
    # ---- sheet 2: folded 1:4, print pose 1:3 ----
    zc = [math.floor(clo[2] / 10) * 10 - 10, math.ceil(chi[2] / 10) * 10 + 10]
    v_cf = View("closed_front", cl, "front", [-60, 60] + zc, 4, 40, 34)
    v_cs = View("closed_side", cl, "right", [-20, 265] + zc, 4, 95, 34)
    cx, cy = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    v_pt = View("print_top", {"printed": pr}, "top", [cx - 135, cx + 135, cy - 135, cy + 135], 3, 200, 30)
    v_pf = View("print_front", {"printed": pr}, "front", [cx - 135, cx + 135, -6, 252], 3, 200, 142)
    views = [v_f, v_s, v_t, v_cf, v_cs, v_pt, v_pf]
    if not (keep and all(os.path.exists(v.png) for v in views)):
        jf = os.path.join(WORK, "lines.json")
        json.dump(dict(views=[v.job() for v in views]), open(jf, "w"))
        r = subprocess.run(["blender", "-b", "-P", os.path.join(R.ROOT, "scripts", "blender_lines.py"), "--", jf],
                           capture_output=True, text=True)
        open(os.path.join(WORK, "lines.log"), "w").write(r.stdout + r.stderr)
    y0 = P["leg_y"][1]
    with ThreadPoolExecutor(8) as ex:
        secs = {(i, wa): ex.submit(section, i, wa, y0) for wa in (0, 90) for i in SEC}
    secs = {k: f.result() for k, f in secs.items()}

    for lang, t in T.items():
        fmt = {k: (num(v) if isinstance(v, (int, float)) else v) for k, v in P.items()}
        fmt["leg_len"] = str(round(P["leg_len"]))
        fmt["env"] = f"{env[0]:.0f} × {env[1]:.0f} × {env[2]:.0f} mm"
        if lang == "pt":
            fmt = {k: (v.replace(".", ",") if isinstance(v, str) and re.fullmatch(r"[\d.]+", v) else v)
                   for k, v in fmt.items()}
        sheets = []

        # sheet 1
        b = v_f.svg() + v_s.svg() + v_t.svg()
        b += label(v_f, t["front"]) + label(v_s, t["side"]) + label(v_t, t["top"], 22)
        gy = v_f.Y(-H)
        b += f'<path class="gl" d="M{v_f.x - 4} {gy:.2f}H{v_f.x + v_f.w + 4}M{v_s.x - 4} {gy:.2f}H{v_s.x + v_s.w + 4}"/>'
        b += dim_h(v_f.X(-Rr), v_f.X(Rr), v_f.Y(0), v_f.y - 6, num(2 * Rr))
        b += dim_v(v_f.Y(0), gy, v_f.X(-Rr), v_f.x - 10, num(H))
        b += dim_h(v_f.X(ftlo[0]), v_f.X(fthi[0]), gy, gy + 7, f"{fthi[0] - ftlo[0]:.0f}")
        b += dim_h(v_s.X(0), v_s.X(D), v_s.Y(0), v_s.y - 6, num(D))
        b += dim_h(v_s.X(ftlo[1]), v_s.X(fthi[1]), gy, gy + 7, f"{fthi[1] - ftlo[1]:.0f}")
        b += dim_h(v_s.X(P["leg_y"][0]), v_s.X(P["leg_y"][1]), v_s.Y(-150), v_s.Y(-150) - 5,
                   num(P["leg_y"][1] - P["leg_y"][0]))
        b += dim_v(v_t.Y(D), v_t.Y(0), v_t.X(-Rr), v_t.x - 10, num(D))
        b += dim_h(v_t.X(-P["ch_half"]), v_t.X(P["ch_half"]), v_t.Y(D), v_t.y - 5, num(2 * P["ch_half"]))
        am = math.asin((P["slot_cy"] - P["seat_cy"]) / P["slot_r"])
        sx, sy = P["slot_r"] * math.cos(am), P["seat_cy"] + P["slot_r"] * math.sin(am)
        b += leader(v_t.X(sx), v_t.Y(sy), v_t.x + v_t.w - 6, v_t.y + v_t.h + 13,
                    f'{t["slot"]}: R{num(P["slot_r"])}, {num(P["slot_w"])} × {num(P["slot_len"])}', "end")
        b += leader(v_t.X(Rr * math.cos(math.radians(50))), v_t.Y(P["seat_cy"] + Rr * math.sin(math.radians(50))),
                    v_t.x + v_t.w - 6, v_t.y + v_t.h + 7, f"R{num(Rr)}", "end")
        b += f'<image x="296" y="150" width="78" height="98" href="../renders/open.png" preserveAspectRatio="xMidYMid slice" clip-path="inset(0)"/>'
        b += f'<text class="vt" x="380" y="246" text-anchor="start">{t["iso"]}</text>'
        nt, _ = table(42, 222, [150], [[x.format(**fmt)] for x in t["note"]], [t["notes"]])
        b += nt
        sheets.append(frame(t, 1, t["s1"], "1:3", b))

        # sheet 2
        b = v_cf.svg() + v_cs.svg() + v_pt.svg() + v_pf.svg()
        b += label(v_cf, t["closed"], 6) + label(v_cs, t["side"], 6)
        b += label(v_pt, t["printp"], 8) + label(v_pf, t["printfront"], 8)
        b += dim_h(v_cf.X(clo[0]), v_cf.X(chi[0]), v_cf.Y(chi[2]), v_cf.y - 5, f"{chi[0] - clo[0]:.0f}")
        b += dim_v(v_cf.Y(chi[2]), v_cf.Y(clo[2]), v_cf.X(clo[0]), v_cf.x - 6, f"{chi[2] - clo[2]:.0f}")
        b += dim_h(v_cs.X(0), v_cs.X(D), v_cs.Y(chi[2]), v_cs.y - 5, num(D))
        bx0, by0 = v_pt.X(cx - 128), v_pt.Y(cy + 128)
        b += f'<rect class="bed" x="{bx0:.2f}" y="{by0:.2f}" width="{256/3:.2f}" height="{256/3:.2f}"/>'
        b += f'<text class="dt" x="{bx0 + 1:.2f}" y="{by0 + 4:.2f}">{t["bed"]}</text>'
        b += dim_h(v_pt.X(lo[0]), v_pt.X(hi[0]), v_pt.Y(lo[1]), v_pt.Y(lo[1]) + 6, f"{env[0]:.0f}")
        b += dim_v(v_pt.Y(hi[1]), v_pt.Y(lo[1]), v_pt.X(hi[0]), v_pt.X(hi[0]) + 8, f"{env[1]:.0f}")
        b += f'<path class="gl" d="M{v_pf.X(cx - 128):.2f} {v_pf.Y(0):.2f}H{v_pf.X(cx + 128):.2f}"/>'
        b += dim_v(v_pf.Y(env[2]), v_pf.Y(0), v_pf.X(hi[0]), v_pf.X(hi[0]) + 10, f"{env[2]:.0f}")
        b += dim_h(v_pf.X(cx - 128), v_pf.X(cx + 128), v_pf.Y(0), v_pf.Y(0) - 0.01 + 6, "256")
        tb, _ = table(302, 30, [56, 50], [[a, c.format(**fmt)] for a, c in t["prset"]], [t["printset"], ""])
        b += tb
        sheets.append(frame(t, 2, t["s2"], "1:4, 1:3", b))

        # sheet 3: sections
        def sec(wa, x, y, den, win):
            g = [f'<g transform="translate({x - win[0]/den:.2f} {y + win[3]/den:.2f}) scale({1/den:.4f} {-1/den:.4f})">']
            g.append(f'<clipPath id="c{wa}{lang}{int(den*10)}"><rect x="{win[0]}" y="{win[2]}" width="{win[1]-win[0]}" height="{win[3]-win[2]}"/></clipPath>')
            g.append(f'<g clip-path="url(#c{wa}{lang}{int(den*10)})">')
            for i, col in SEC.items():
                if secs[(i, wa)]:
                    g.append(f'<path d="{secs[(i, wa)]}" fill="{col}" stroke="{INK}" stroke-width="{0.3*den:.2f}" fill-rule="evenodd"/>')
            g.append("</g></g>")
            return "".join(g)
        wo = [-95, 95, -130, 10]; xo, yo = 30, 40
        ax, az = P["wing_ax"]
        X = lambda u: xo + (u - wo[0]); Y = lambda v: yo + (wo[3] - v)
        b = sec(0, xo, yo, 1, wo)
        b += f'<text class="vt" x="{xo}" y="{yo + 136}">{t["secopen"]} (1:1)</text>'
        wd = [-48, 48, -33, 4]
        b += sec(0, 30, 192, 0.5, wd)
        b += f'<text class="vt" x="30" y="272">{t["detail"]} (2:1)</text>'
        dX = lambda u: 30 + (u - wd[0]) * 2; dY = lambda v: 192 + (wd[3] - v) * 2
        b += leader(dX(ax + P["wing_pin_d"]/2 + P["hinge_clear_r"]/2), dY(az), dX(46), dY(-1), f'{t["clear"]} {fmt["hinge_clear_r"]}')
        b += leader(dX(-P["pin_d"]/2 - P["hinge_clear_r"]/2), dY(P["a0_z"]), dX(-30), dY(-23), f'{t["clear"]} {fmt["hinge_clear_r"]}', "end")
        b += f'<path class="cl" d="M{X(-ax):.2f} {Y(8):.2f}V{Y(-22):.2f}M{X(ax):.2f} {Y(8):.2f}V{Y(-22):.2f}M{X(0):.2f} {Y(8):.2f}V{Y(-60):.2f}"/>'
        b += dim_h(X(-ax), X(ax), Y(8), Y(8) - 7, num(2 * ax))
        b += dim_v(Y(0), Y(az), X(-70), X(-70) - 8, num(-az))
        b += f'<path class="dl" d="M{X(-70):.2f} {Y(az):.2f}H{X(-ax):.2f}"/>'
        b += dim_v(Y(0), Y(P["a0_z"]), X(-84), X(-84) - 8, num(-P["a0_z"]))
        b += f'<path class="dl" d="M{X(-84):.2f} {Y(P["a0_z"]):.2f}H{X(0):.2f}"/>'
        b += leader(X(ax), Y(az), X(70), Y(-2) - 14, f'{t["wingpin"]} Ø{num(P["wing_pin_d"])}')
        b += leader(X(0), Y(P["a0_z"]), X(74), Y(-40), f'{t["legpin"]} Ø{num(P["pin_d"])}')
        b += dim_v(Y(0), Y(-P["wing_t_root"]), X(60), X(60) + 14, num(P["wing_t_root"]))
        wc = [-60, 60, -150, 170]; xc, yc = 250, 40
        b += sec(90, xc, yc, 2, wc)
        b += f'<text class="vt" x="{xc}" y="{yc + 160 + 8}">{t["secclosed"]} (1:2)</text>'
        lx, ly = 318, 44
        for k, (name, col) in enumerate(zip(t["legend"], [SEC[0], SEC[1], SEC[3], SEC[6], SEC[10]])):
            b += f'<rect x="{lx}" y="{ly + k*7}" width="7" height="4" fill="{col}" stroke="{INK}" stroke-width="0.25"/><text class="td" x="{lx + 10}" y="{ly + k*7 + 3.4}">{html.escape(name)}</text>'
        b += f'<text class="td" x="{lx}" y="{ly + 44}">{html.escape(t["note"][0].format(**fmt))}</text>'
        b += f'<text class="td" x="{lx}" y="{ly + 50}">{html.escape(t["note"][1])}</text>'
        sheets.append(frame(t, 3, t["s3"], "1:1, 1:2, 2:1", b))

        # sheet 4: parts
        b = f'<text class="vt big" x="30" y="32">{t["parts"]}</text>'
        tb, yy = table(30, 36, [12, 120, 12, 52, 90], [[c.format(**fmt) for c in r] for r in t["prow"]], t["pcols"], 7)
        b += tb
        # the leg, 1:2
        L, dd = P["leg_len"] / 2, P["leg_d"] / 2
        lx, ly = 30, yy + 30
        b += f'<text class="vt big" x="30" y="{yy + 16}">{t["legdraw"]} (1:2)</text>'
        b += f'<rect x="{lx}" y="{ly}" width="{L:.2f}" height="{dd:.2f}" fill="{FILL["legs"]}" stroke="{INK}" stroke-width="0.3"/>'
        b += f'<path class="cl" d="M{lx - 4} {ly + dd/2:.2f}H{lx + L + 4:.2f}"/>'
        b += dim_h(lx, lx + L, ly + dd, ly + dd + 8, fmt["leg_len"])
        b += dim_v(ly, ly + dd, lx + L, lx + L + 8, "Ø" + num(P["leg_d"]))
        sd = P["socket_depth"] / 2
        b += f'<path class="dl" d="M{lx + sd:.2f} {ly - 1}V{ly + dd + 1:.2f}"/>'
        b += dim_h(lx, lx + sd, ly, ly - 6, num(P["socket_depth"]))
        b += f'<circle cx="{lx + sd/2:.2f}" cy="{ly + dd/2:.2f}" r="{P["screw_d"]/4:.2f}" fill="none" stroke="{INK}" stroke-width="0.25"/>'
        y2 = ly + dd + 26
        b += f'<text class="vt big" x="30" y="{y2}">{t["assembly"]}</text>'
        tb, y3 = table(30, y2 + 4, [10, 176], [[str(k + 1), s.format(**fmt)] for k, s in enumerate(t["steps"])], None, 6.4)
        b += tb
        b += f'<image x="300" y="{yy + 6}" width="105" height="140" href="../renders/closed.png" preserveAspectRatio="xMidYMid slice"/>'
        sheets.append(frame(t, 4, t["s4"], "1:2", b))

        page = f'''<!doctype html><html lang="{t["lang"]}"><meta charset="utf-8"><title>{html.escape(t["title"])}: {html.escape(t["doc"])}</title>
<style>
@font-face{{font-family:Fredoka;src:url(../fonts/fredoka.woff2) format("woff2");font-weight:300 700;font-stretch:75% 125%}}
@font-face{{font-family:"Instrument Sans";src:url(../fonts/instrument-sans.woff2) format("woff2");font-weight:400 700;font-stretch:75% 100%}}
@page{{size:420mm 297mm;margin:0}}
html,body{{margin:0;background:#888}}
.sheet{{width:420mm;height:297mm;background:#fff;margin:0 auto 6mm;page-break-after:always;break-after:page}}
.sheet svg{{width:100%;height:100%;display:block;font-family:"Instrument Sans",Arial,sans-serif}}
.fr{{fill:none;stroke:{INK};stroke-width:.5}}
.dl{{fill:none;stroke:{INK};stroke-width:.18}}.cl{{fill:none;stroke:{INK};stroke-width:.18;stroke-dasharray:6 1.5 1 1.5}}
.gl{{fill:none;stroke:{INK};stroke-width:.35}}.ah{{fill:{INK}}}
.bed{{fill:none;stroke:#c43a06;stroke-width:.3;stroke-dasharray:3 1.5}}
.dt{{font-size:3.1px;fill:{INK};font-variant-numeric:tabular-nums}}
.vt{{font:600 4px Fredoka,Arial,sans-serif;fill:{INK}}}.vt.big{{font-size:5.4px}}
.tb rect,.tb path{{fill:none;stroke:{INK};stroke-width:.35}}
.t1{{font:600 5px Fredoka,Arial,sans-serif}}.t2{{font-size:3.2px}}.t3{{font-size:2.7px}}
.th{{font:600 3.3px "Instrument Sans",Arial,sans-serif}}.td{{font-size:3.3px}}.tl{{stroke:{INK};stroke-width:.15}}
@media print{{html,body{{background:none}}.sheet{{margin:0}}}}
</style>
{"".join(sheets)}</html>'''
        hf = os.path.join(OUT, t["file"] + ".html")
        open(hf, "w", encoding="utf-8").write(page)
        pdf = os.path.join(OUT, t["file"] + ".pdf")
        subprocess.run(["chromium", "--headless=new", "--no-sandbox", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf}", "file://" + hf], capture_output=True)
        print("wrote", pdf if os.path.exists(pdf) else "NO PDF: " + pdf)
        # previews of the sheets for the project page
        subprocess.run(["pdftoppm", "-r", "60", "-jpeg", "-jpegopt", "quality=85", pdf,
                        os.path.join(OUT, t["file"])], capture_output=True)


if __name__ == "__main__":
    main()
