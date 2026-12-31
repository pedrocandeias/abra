#!/usr/bin/env python3
"""The stool in a real place: Blender renders laid over a photograph.

    python3 scripts/get_scene_assets.py      # once: the photo and its HDRI, CC0
    python3 scripts/render_scene.py [--draft]

The photographs and the light measured at the same spot are Poly Haven's "Autumn
Park" (CC0). They are downloaded to out/assets/ and are not part of the repo; the
finished images go to docs/renders/scene_*.jpg. The camera is matched by hand: a
24 mm lens at eye height, looking at the column of the HDRI the photo shows."""
import json, os, subprocess, sys
from PIL import Image
import render_hq as R

A = os.path.join(R.ROOT, "out", "assets", "polyhaven", "autumn_park")
HDRI = os.path.join(A, "autumn_park_4k.exr")
# photo, column of the HDRI at its centre (0..1), camera pitch in degrees
PLATE = dict(photo=os.path.join(A, "DSC_0228.jpg"), pano_u=0.886, pitch=1.8, lens=24, eye=1.5)
FLOOR = -0.44


def shots():
    op, cl = R.export("open"), R.export("closed")
    base = dict(hdri=HDRI, floor_z=FLOOR, samples=160, exposure=-1.1, sink=0.012, **PLATE)
    return [
        # close: the open stool on the lawn
        dict(base, name="scene_open", res=[1800, 1200], subject=[0, 0.12, 0], dist=3.6,
             crop=[0.5, 0.85, 0.29], items=[{"files": op, "turn": 150}]),
        # wide: the park, someone sitting, and a second stool folded on the grass.
        # The figure is scripts/make_human.py's, if it has been built.
        dict(base, name="scene_park", res=[1600, 2000], subject=[0, 0.12, 0], dist=4.3,
             side=0.25, crop=[0.47, 0.6, 0.42], human="sit",
             items=[{"files": op, "turn": 100},
                    {"files": cl, "turn": 20, "tip": 90, "at": [-0.85, 0.25, 0], "drop": True}]),
    ]


def main():
    draft = "--draft" in sys.argv
    if not os.path.exists(HDRI):
        sys.exit("run python3 scripts/get_scene_assets.py first")
    todo = shots()
    for s in todo:
        s["out"] = os.path.join(R.WORK, "raw", s["name"] + ".png")
        with Image.open(s["photo"]) as im:
            s["photo_aspect"] = im.height / im.width
        if draft:
            s["res"] = [s["res"][0] // 2, s["res"][1] // 2]; s["samples"] = 24
    job = dict(R.colours(), wood_dark="#a97f4c", figure_col="#9c968d", shots=todo)
    jf = os.path.join(R.WORK, "plate.json")
    json.dump(job, open(jf, "w"))
    r = subprocess.run(["blender", "-b", "-P", os.path.join(R.ROOT, "scripts", "blender_plate.py"),
                        "--", jf], capture_output=True, text=True)
    open(os.path.join(R.WORK, "plate.log"), "w").write(r.stdout + r.stderr)
    for s in todo:
        if not os.path.exists(s["out"]):
            sys.exit(f"no render for {s['name']}; see {R.WORK}/plate.log")
        fg = Image.open(s["out"]).convert("RGBA")
        bg = Image.open(s["photo"]).convert("RGB")
        # the same window of the photo that the camera was given
        cx, cy, fr = s.get("crop", (0.5, 0.5, 1.0))
        w = bg.width * fr; h = w * fg.height / fg.width
        x0, y0 = cx * bg.width - w / 2, cy * bg.height - h / 2
        bg = bg.crop(tuple(round(v) for v in (x0, y0, x0 + w, y0 + h))) \
               .resize(fg.size, Image.LANCZOS).convert("RGBA")
        out = os.path.join(R.WORK if draft else R.OUT, s["name"] + ".jpg")
        Image.alpha_composite(bg, fg).convert("RGB").save(out, quality=90, optimize=True)
        print("wrote", out)


if __name__ == "__main__":
    main()
