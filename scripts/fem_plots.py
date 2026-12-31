#!/usr/bin/env python3
"""Stress maps from the last run of scripts/fem.py. Run from the repo root:

    python3 scripts/fem_plots.py

For every load case it writes docs/fem/<body>_<n>.png: two views of the part's
surface, coloured by how close the material is to the assumed strength it comes
nearest to (in the layer plane, across layers or between layers) at the load of
the case. The scale is the same in every image and follows a square root, so low
values still show: see RAMP. The images carry no text; captions and the scale
are the page's. docs/fem/cases.json lists what was written.
"""
import json, os
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "out", "fem")
OUT = os.path.join(ROOT, "docs", "fem")
PX = 6          # pixels per voxel
SKIN = 3        # voxels under the surface whose highest value is shown
GAP = 10        # voxels between the two views
# share of the assumed strength -> colour; position on the ramp = sqrt(share)
RAMP = [(0.0, "#e9e7e2"), (0.25, "#ffd2b5"), (0.45, "#ff9a63"), (0.65, "#ff5a1f"),
        (0.85, "#b83200"), (1.0, "#5c1500")]
OVER = "#1c0700"   # at or past the assumed strength
# two views per body: (axis looked along, from the + side?, horizontal axis,
# flip horizontal?, vertical axis). Vertical always points up in the image.
VIEWS = {
    "wing":    [(2, True, 0, False, 1), (2, False, 0, True, 1)],     # top, underside
    "chassis": [(2, True, 1, False, 0), (0, True, 1, False, 2)],     # top, side
    "trestle": [(0, True, 1, False, 2), (0, False, 1, True, 2)],     # outside, inside
}


def colour(v):
    t = np.sqrt(np.clip(v, 0, 1))
    stops = np.array([s for s, _ in RAMP])
    cols = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in RAMP], float)
    rgb = np.stack([np.interp(t, stops, cols[:, k]) for k in range(3)], -1)
    rgb[v >= 1] = [int(OVER[i:i + 2], 16) for i in (1, 3, 5)]
    return rgb


def view(grid, val, axis, plus, hax, flip, vax):
    """Surface value and depth of the first solid voxel seen along `axis`."""
    g = np.moveaxis(grid, (hax, vax, axis), (0, 1, 2))
    v = np.moveaxis(val, (hax, vax, axis), (0, 1, 2))
    if plus:
        g, v = g[:, :, ::-1], v[:, :, ::-1]
    hit = g.any(2)
    first = g.argmax(2)
    out = np.zeros(hit.shape)
    for k in range(SKIN):
        idx = np.clip(first + k, 0, g.shape[2] - 1)
        out = np.maximum(out, np.take_along_axis(v, idx[:, :, None], 2)[:, :, 0])
    depth = first.astype(float)
    if flip:
        hit, out, depth = hit[::-1], out[::-1], depth[::-1]
    # image rows run down, the vertical axis up
    return hit.T[::-1], out.T[::-1], depth.T[::-1]


def shade(hit, depth):
    """A little relief from the depth map, so the shape reads."""
    d = np.where(hit, depth, depth[hit].max() if hit.any() else 0)
    gy, gx = np.gradient(d)
    s = 1 - 0.035 * np.clip(gx + gy, -3, 3)
    return np.clip(s, 0.86, 1.08)


def main():
    os.makedirs(OUT, exist_ok=True)
    res = json.load(open(os.path.join(SRC, "results.json")))
    listed = []
    for body, views in VIEWS.items():
        f = np.load(os.path.join(SRC, body + "_fields.npz"))
        shape = tuple(f["shape"]); vox = f["vox"]
        grid = np.zeros(shape, bool); grid[vox[:, 0], vox[:, 1], vox[:, 2]] = True
        for n, util in enumerate(f["util"]):
            val = np.zeros(shape, np.float32); val[vox[:, 0], vox[:, 1], vox[:, 2]] = util
            tiles = []
            for vw in views:
                hit, v, depth = view(grid, val, *vw)
                rgb = colour(v) * shade(hit, depth)[:, :, None]
                rgba = np.dstack([np.clip(rgb, 0, 255), hit * 255.0]).astype(np.uint8)
                tiles.append(rgba)
            h = max(t.shape[0] for t in tiles)
            row = []
            for i, t in enumerate(tiles):
                pad = np.zeros((h - t.shape[0], t.shape[1], 4), np.uint8)
                row.append(np.vstack([pad, t]))
                if i < len(tiles) - 1:
                    row.append(np.zeros((h, GAP, 4), np.uint8))
            im = Image.fromarray(np.hstack(row), "RGBA")
            im = im.resize((im.width * PX, im.height * PX), Image.NEAREST)
            im = im.filter(ImageFilter.GaussianBlur(PX * 0.35))
            name = f"{body}_{n + 1}.png"
            im.save(os.path.join(OUT, name), optimize=True)
            r = res["results"][body][n]
            listed.append(dict(file=name, body=body, case=r["case"], width=im.width,
                               height=im.height,
                               peak=round(float(np.percentile(util, 99.9)) * 100)))
            print(name, im.size, "99.9 % level:", listed[-1]["peak"], "% of the assumed strength")
    json.dump(dict(ramp=RAMP, over=OVER, cases=listed),
              open(os.path.join(OUT, "cases.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
