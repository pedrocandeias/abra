#!/usr/bin/env python3
"""Studio renders and the open/close animation, made in Blender from cad/assembly.scad.

    python3 scripts/render_hq.py [stills|anim|all] [--draft] [--only NAME ...]

Each pose is exported from the one model as three STL files (printed part, legs,
feet), rendered with Cycles on a transparent film, and laid over the page background.
The human figure is the one built by scripts/make_human.py (after
scripts/get_human_assets.py), or a plain mannequin when that has not been run; it
is there for scale and is not part of the design."""
import json, os, re, shutil, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "renders")
WORK = os.path.join(ROOT, "out", "hq")
BG = (248, 248, 248)
PARTS = ("printed", "legs", "feet")
CENTRE = [0, 0.122, -0.2]


def colours():
    s = open(os.path.join(ROOT, "cad", "assembly.scad")).read()
    return {k: re.search(k + r'\s*=\s*"(#\w+)"', s)[1] for k in ("print_col", "wood_col", "foot_col")}


def export(pose, parts=PARTS, extra=()):
    """STL files of the stool at a pose: {part: path}."""
    key = re.sub(r"\W", "", str(pose))
    files = {}
    for part in parts:
        f = os.path.join(WORK, "stl", f"{key}_{part}.stl")
        p = f'pose="{pose}"' if isinstance(pose, str) else f"pose={pose}"
        subprocess.run(["openscad", "--backend=manifold", "--export-format=binstl", "-D", p,
                        "-D", f'part="{part}"', "-D", "show_ground=true", *extra, "-o", f,
                        os.path.join(ROOT, "cad", "assembly.scad")], check=True, capture_output=True)
        files[part] = f
    return files


def cam(az, el, dist, target=CENTRE, lens=70):
    return {"az": az, "el": el, "dist": dist, "target": target, "lens": lens}


def stills():
    op, cl = export("open"), export("closed")
    seat = {"files": {"printed": op["printed"]}}
    return [
        dict(name="open", res=[1600, 1200], items=[{"files": op}], floor_z=-0.44, cam=cam(-35, 22, 1.80)),
        dict(name="closed", res=[1600, 1200], items=[{"files": cl}], floor_z=-0.44,
             cam=cam(-55, 18, 2.30, [0, 0.122, -0.15])),
        dict(name="seat", res=[1600, 1200], items=[seat], floor_z=-0.09,
             cam=cam(-150, 52, 1.30, [0, 0.122, -0.02])),
        dict(name="print", res=[1600, 1200], items=[{"files": export("print", ("printed",))}],
             floor_z=0, bed=True, cam=cam(-35, 28, 1.45, [0, 0, 0.11])),
        dict(name="sequence", res=[2800, 1000], floor_z=-0.44,
             items=[{"files": export(p), "at": [x, 0, 0]}
                    for p, x in ((0, -0.78), (0.45, -0.28), (0.9, 0.24), (1, 0.8))],
             cam=cam(-25, 14, 7.6, [0.02, 0.122, -0.16], lens=110)),
        dict(name="person_sitting", res=[1200, 1600], items=[{"files": op}], floor_z=-0.44, human="sit",
             cam=cam(-40, 10, 5.00, [0, 0.0, 0.1], lens=85)),
        dict(name="person_carrying", res=[1200, 1600], floor_z=0, human="carry",
             items=[{"files": cl, "hang_at": [0.275, 0, 0.80], "grip_y": 0.119, "grip_drop": 0.05}],
             cam=cam(-40, 8, 5.50, [0.05, 0, 0.87], lens=85)),
    ]


def blender(shots, draft):
    for s in shots:
        s["out"] = os.path.join(WORK, "raw", s["name"] + ".png")
        s.setdefault("samples", 64)
        if draft:
            s["res"] = [s["res"][0] // 2, s["res"][1] // 2]
            s["samples"] = 24
    job = dict(colours(), wood_dark="#a97f4c", figure_col="#9c968d", shots=shots)
    jf = os.path.join(WORK, "job.json")
    json.dump(job, open(jf, "w"))
    r = subprocess.run(["blender", "-b", "-P", os.path.join(ROOT, "scripts", "blender_scene.py"), "--", jf],
                       capture_output=True, text=True)
    open(os.path.join(WORK, "blender.log"), "w").write(r.stdout + r.stderr)
    for s in shots:
        if not os.path.exists(s["out"]):
            sys.exit(f"no render for {s['name']}; see {WORK}/blender.log")


def flatten(src, dst):
    im = Image.open(src).convert("RGBA")
    bg = Image.new("RGBA", im.size, BG + (255,))
    Image.alpha_composite(bg, im).convert("RGB").save(dst)


def web_frames(raws, dest):
    """One JPEG per pose, closed to open, for the slider on the project page."""
    d = os.path.join(dest, "frames")
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    for i, src in enumerate(raws):
        im = Image.open(src).convert("RGBA")
        bg = Image.new("RGBA", im.size, BG + (255,))
        Image.alpha_composite(bg, im).convert("RGB").save(
            os.path.join(d, f"f{i:02d}.jpg"), quality=84, optimize=True, progressive=True)


def main():
    args = sys.argv[1:]
    what = next((a for a in args if a in ("stills", "anim", "all")), "all")
    draft = "--draft" in args
    only = args[args.index("--only") + 1:] if "--only" in args else None
    for d in ("stl", "raw", "frames"):
        os.makedirs(os.path.join(WORK, d), exist_ok=True)
    dest = os.path.join(WORK, "draft") if draft else OUT
    os.makedirs(dest, exist_ok=True)

    if what in ("stills", "all"):
        shots = [s for s in stills() if not only or s["name"] in only]
        blender(shots, draft)
        for s in shots:
            flatten(s["out"], os.path.join(dest, s["name"] + ".png"))
            print(os.path.join(dest, s["name"] + ".png"))

    if what in ("anim", "all") and not only:
        n = 12 if draft else 40          # poses from closed to open
        ease = lambda x: x * x * (3 - 2 * x)
        shots = [dict(name=f"f{i:03d}", res=[1200, 1350], samples=40, floor_z=-0.44,
                      items=[{"files": {k: shutil.copy(v, v.replace(".stl", f"_{i}.stl"))
                                        for k, v in export(round(ease(i / (n - 1)), 4)).items()}}],
                      cam=cam(-35, 18, 1.75, [0, 0.122, -0.15])) for i in range(n)]
        blender(shots, draft)
        hold = 6
        order = [0] * hold + list(range(n)) + [n - 1] * hold + list(range(n - 1, -1, -1))
        fr = os.path.join(WORK, "frames")
        for f in os.listdir(fr):
            os.remove(os.path.join(fr, f))
        for j, i in enumerate(order):
            flatten(shots[i]["out"], os.path.join(fr, f"a{j:05d}.png"))
        web_frames([s["out"] for s in shots], dest)
        mp4 = os.path.join(dest, "open_close.mp4")
        ff = ["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i", os.path.join(fr, "a%05d.png")]
        subprocess.run(ff + ["-pix_fmt", "yuv420p", "-vf", "scale=800:-2", mp4], check=True)
        print(mp4)


if __name__ == "__main__":
    main()
