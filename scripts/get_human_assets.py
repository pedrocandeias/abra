#!/usr/bin/env python3
"""Fetch what scripts/make_human.py needs to build the human figure for the renders.

    python3 scripts/get_human_assets.py

Downloads into out/assets/dl/, safe to run again (finished steps are skipped):

- MPFB 2 (MakeHuman for Blender), GPL-3.0 code with CC0 data, from
  extensions.blender.org. Installed as a Blender extension in the user repository
  (~/.config/blender/<version>/extensions/user_default/mpfb). It is not enabled in the
  preferences; make_human.py enables it for its own session only.
- MakeHuman asset packs, CC0, from files.makehumancommunity.org (listed at
  http://static.makehumancommunity.org/assets/assetpacks.html), unpacked to
  out/assets/mh/. make_human.py reads them from there by path, so nothing is copied
  into MPFB's own data folder.

Nothing here is committed: out/ is generated."""
import hashlib, os, subprocess, sys, urllib.request, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DL = os.path.join(ROOT, "out", "assets", "dl")
MH = os.path.join(ROOT, "out", "assets", "mh")

MPFB = ("mpfb-2.0.18.zip",
        "https://extensions.blender.org/download/"
        "sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip",
        "c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad")
# name: (url, a file that exists once the pack is unpacked)
PACKS = {
    # skins, eyes, eyebrows, eyelashes, teeth, hair, casual suits, shoes
    "makehuman_system_assets": (
        "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip",
        "skins/young_caucasian_male/young_caucasian_male.mhmat"),
}


def fetch(url, dest):
    if os.path.exists(dest):
        return
    print("downloading", url, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": "get_human_assets"})
    with urllib.request.urlopen(req) as r, open(dest + ".part", "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    os.replace(dest + ".part", dest)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def unpack(zf, dest):
    """Extract, refusing any member that would land outside dest."""
    base = os.path.realpath(dest)
    with zipfile.ZipFile(zf) as z:
        for m in z.infolist():
            target = os.path.realpath(os.path.join(base, m.filename))
            if target != base and not target.startswith(base + os.sep):
                sys.exit(f"unsafe path in {zf}: {m.filename}")
        z.extractall(base)


def main():
    os.makedirs(DL, exist_ok=True)
    os.makedirs(MH, exist_ok=True)

    name, url, digest = MPFB
    zf = os.path.join(DL, name)
    fetch(url, zf)
    if sha256(zf) != digest:
        sys.exit(f"{zf}: checksum mismatch, delete it and run again")
    probe = ("import bpy, os; print('MPFB_AT', os.path.isdir(os.path.join("
             "bpy.utils.user_resource('EXTENSIONS'), 'user_default', 'mpfb')))")
    r = subprocess.run(["blender", "-b", "--python-expr", probe], capture_output=True, text=True)
    if "MPFB_AT True" in r.stdout:
        print("MPFB already installed")
    else:
        # Blender must be able to read the file: keep it under the project (snap).
        r = subprocess.run(["blender", "--command", "extension", "install-file", "-r", "user_default", zf],
                           capture_output=True, text=True)
        if "Installed" not in r.stdout:
            sys.exit("could not install MPFB:\n" + r.stdout[-2000:] + r.stderr[-2000:])
        print("MPFB installed")

    for pack, (url, marker) in PACKS.items():
        if os.path.exists(os.path.join(MH, marker)):
            print(pack, "already unpacked")
            continue
        zf = os.path.join(DL, os.path.basename(url))
        fetch(url, zf)
        unpack(zf, MH)
        print(pack, "unpacked to", MH)


if __name__ == "__main__":
    main()
