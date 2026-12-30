#!/usr/bin/env python3
"""Close-ups of the mechanism, cut open: stills and two animations, made in Blender
from cad/assembly.scad with cut_y set.

    python3 scripts/render_mech.py [--draft] [--test]

mechanism_coupling.mp4   zoom on the three hinges, cut through the coupling: the
                         finger under each wing pushes the lever on its trestle
mechanism_fold.mp4       the whole fold in section: wings, stops, trestles, legs
mechanism_coupling.png   three moments of the coupling
mechanism_open.png, mechanism_closed.png   the section, open and closed

The chassis, wings and trestles get different colours so the bodies can be told
apart; the real print is one colour. --test renders three frames of each."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import render_hq as R

BODY_COLS = {"chassis": "#2b3236", "wings": "#ff5a1f", "trestles": "#f2b84b"}
PRINTED = ("chassis", "wings", "trestles")
CUT_COUPLING = 3.6     # mm, half way up the finger and lever
CUT_FOLD = 22.0        # mm, through the first wing and trestle knuckles and a socket


def export(pose, cut, parts, tag):
    files = {}
    for part in parts:
        f = os.path.join(R.WORK, "stl", f"m{tag}_{part}.stl")
        subprocess.run(["openscad", "--backend=manifold", "--export-format=binstl", "-D", f"pose={pose}",
                        "-D", f'part="{part}"', "-D", f"cut_y={cut}", "-o", f,
                        os.path.join(R.ROOT, "cad", "assembly.scad")], check=True, capture_output=True)
        files[part] = f
    return files


def blender(shots, draft):
    cols = R.colours
    R.colours = lambda: dict(cols(), body_cols=BODY_COLS)
    try:
        R.blender(shots, draft)
    finally:
        R.colours = cols


def film(name, poses, cut, parts, res, camera, dest, draft):
    with ThreadPoolExecutor(6) as ex:
        files = list(ex.map(lambda ip: export(ip[1], cut, parts, f"{name}{ip[0]:03d}"), enumerate(poses)))
    shots = [dict(name=f"{name}{i:03d}", res=list(res), samples=48, floor_z=-0.6, light=0.8,
                  items=[{"files": f}], cam=camera) for i, f in enumerate(files)]
    blender(shots, draft)
    n, hold = len(shots), 8
    order = [0] * hold + list(range(n)) + [n - 1] * hold + list(range(n - 1, -1, -1))
    fr = os.path.join(R.WORK, "frames")
    for f in os.listdir(fr):
        os.remove(os.path.join(fr, f))
    for j, i in enumerate(order):
        R.flatten(shots[i]["out"], os.path.join(fr, f"a{j:05d}.png"))
    mp4 = os.path.join(dest, f"mechanism_{name}.mp4")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "24", "-i",
                    os.path.join(fr, "a%05d.png"), "-pix_fmt", "yuv420p",
                    "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", mp4], check=True)
    print(mp4)
    return shots


def main():
    draft, test = "--draft" in sys.argv, "--test" in sys.argv
    for d in ("stl", "raw", "frames"):
        os.makedirs(os.path.join(R.WORK, d), exist_ok=True)
    dest = os.path.join(R.WORK, "draft") if draft or test else R.OUT
    os.makedirs(dest, exist_ok=True)
    n = 3 if test else 40
    ease = lambda x: x * x * (3 - 2 * x)
    steps = [ease(i / (n - 1)) for i in range(n)]

    # the coupling works over the last 20 degrees of the wings: show the last 36
    cam_c = R.cam(-14, 16, 1.2, [0, CUT_COUPLING / 1000, -0.019], lens=300)
    a = film("coupling", [round(0.6 + 0.4 * s, 4) for s in steps], CUT_COUPLING, PRINTED, (1200, 900), cam_c, dest, draft)
    cam_f = R.cam(-10, 12, 1.9, [0, CUT_FOLD / 1000, -0.025], lens=160)
    b = film("fold", [round(s, 4) for s in steps], CUT_FOLD, PRINTED + ("legs", "feet"), (1200, 1000), cam_f, dest, draft)

    R.flatten(b[0]["out"], os.path.join(dest, "mechanism_closed.png"))
    R.flatten(b[-1]["out"], os.path.join(dest, "mechanism_open.png"))
    from PIL import Image
    pick = [a[0], a[len(a) * 5 // 8], a[-1]]
    ims = [Image.open(s["out"]).convert("RGBA") for s in pick]
    w, h = ims[0].size
    strip = Image.new("RGBA", (w * 3, h), R.BG + (255,))
    for i, im in enumerate(ims):
        strip.alpha_composite(im, (w * i, 0))
    strip.convert("RGB").save(os.path.join(dest, "mechanism_coupling.png"))
    for f in ("mechanism_closed.png", "mechanism_open.png", "mechanism_coupling.png"):
        print(os.path.join(dest, f))


if __name__ == "__main__":
    main()
