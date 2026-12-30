#!/usr/bin/env bash
# Renders of the stool and the open/close animation, all from cad/assembly.scad.
# Run from the repo root: scripts/render.sh [stills|anim|all]
set -euo pipefail
cd "$(dirname "$0")/.."
what="${1:-all}"
out=docs/renders
mkdir -p "$out" out/frames

common=(--backend=manifold --colorscheme=Tomorrow --projection=p)
size=1600,1200

still() {  # name, camera, then extra -D options
    local name=$1 cam=$2; shift 2
    openscad "${common[@]}" --imgsize=$size --camera="$cam" "$@" \
        -o "$out/$name.png" cad/assembly.scad 2>/dev/null
    echo "$out/$name.png"
}

if [[ $what == stills || $what == all ]]; then
    still open        0,122,-200,68,0,35,1750   -D 'pose="open"'   -D show_ground=true
    still open_low    0,122,-200,82,0,20,1750   -D 'pose="open"'   -D show_ground=true
    still open_top    0,122,0,0,0,0,1300        -D 'pose="open"'
    still open_under  0,122,-120,115,0,35,1500  -D 'pose="open"'
    still closed      0,122,-150,72,0,55,2000   -D 'pose="closed"'
    still half        0,122,-150,68,0,35,2000   -D 'pose=0.5'      -D show_ground=true
    still print       0,0,120,62,0,35,1150      -D 'pose="print"'  -D show_bed=true
    still hinge_top   0,60,0,55,0,25,330         -D 'pose="open"'   -D show_legs=false
    still hinge_under 0,60,-25,118,0,160,420     -D 'pose="open"'   -D show_legs=false
    openscad "${common[@]}" --imgsize=$size --autocenter --viewall --camera=0,0,0,65,0,30,0 \
        -o "$out/coupon.png" cad/print/coupon_hinge.scad 2>/dev/null
    echo "$out/coupon.png"
    still seat        0,122,-10,38,0,160,900       -D 'pose="open"'   -D show_legs=false
    still rear_socket 0,180,-50,100,0,200,700      -D 'pose="open"'
    still foot        133,2,-410,72,0,25,380    -D 'pose="open"'   -D show_ground=true
    # sequence strip: closed -> wings down -> open
    for i in 0 1 2 3; do
        p=$(python3 -c "print([0,0.33,0.66,1][$i])")
        openscad "${common[@]}" --imgsize=700,1000 --camera=0,122,-140,72,0,35,2150 \
            -D "pose=$p" -D show_ground=true -o out/frames/seq$i.png cad/assembly.scad 2>/dev/null
    done
    convert out/frames/seq0.png out/frames/seq1.png out/frames/seq2.png out/frames/seq3.png \
        +append "$out/sequence.png"
    echo "$out/sequence.png"
fi

if [[ $what == anim || $what == all ]]; then
    n=72
    rm -f out/frames/a*.png
    openscad "${common[@]}" --imgsize=800,900 --camera=0,122,-140,72,0,35,2150 \
        -D anim=true -D show_ground=true --animate=$n \
        -o out/frames/a.png cad/assembly.scad 2>/dev/null
    ffmpeg -loglevel error -y -framerate 24 -i out/frames/a%05d.png \
        -pix_fmt yuv420p -vf "scale=800:-2" "$out/open_close.mp4"
    ffmpeg -loglevel error -y -framerate 24 -i out/frames/a%05d.png \
        -vf "scale=520:-1:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse" \
        -loop 0 "$out/open_close.gif"
    echo "$out/open_close.mp4"; echo "$out/open_close.gif"
fi
