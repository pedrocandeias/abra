#!/usr/bin/env python3
"""Download the photograph and the HDRI used by scripts/render_scene.py.

    python3 scripts/get_scene_assets.py

Poly Haven, "Autumn Park" by Sergej Majboroda, CC0 (https://polyhaven.com/a/autumn_park).
About 40 MB, into out/assets/polyhaven/autumn_park/, which is not committed."""
import os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(ROOT, "out", "assets", "polyhaven", "autumn_park")
BASE = "https://dl.polyhaven.org/file/ph-assets/HDRIs/"
FILES = {
    "autumn_park_4k.exr": BASE + "exr/4k/autumn_park_4k.exr",
    "DSC_0228.jpg": BASE + "extra/Backplates/autumn_park/jpg_pretty/DSC_0228.jpg",
}

os.makedirs(DEST, exist_ok=True)
for name, url in FILES.items():
    path = os.path.join(DEST, name)
    if os.path.exists(path) and os.path.getsize(path) > 1e6:
        print("have", name)
        continue
    print("getting", name)
    req = urllib.request.Request(url, headers={"User-Agent": "render-assets"})
    with urllib.request.urlopen(req, timeout=600) as r, open(path + ".part", "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    os.replace(path + ".part", path)
