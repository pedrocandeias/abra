"""The human figure for the renders, built with MPFB 2 (MakeHuman for Blender).

    python3 scripts/get_human_assets.py          # once: add-on and CC0 asset pack
    blender -b -P scripts/make_human.py           # both poses, about a minute
    blender -b -P scripts/make_human.py -- sit    # one pose

Writes out/assets/human_sit.blend and out/assets/human_carry.blend. Each holds one
collection, "human": the posed figure as plain meshes (pose and modifiers applied, no
armature), textures packed. scripts/blender_scene.py appends it with human(pose, at).

The figure follows mannequin() in scripts/blender_scene.py: metres, facing -Y, the
figure's left hand on +X.
  sit:   origin on the seat top (z = 0) at the straight front edge's middle, floor at
         z = -SEAT_H, hips over y = HIP_Y.
  carry: origin on the floor under the pelvis; the left hand is closed round the
         handle of the folded stool, whose hand slot is centred on GRIP.
It is there for scale and is not part of the design."""
import bpy, addon_utils, math, os, sys
from mathutils import Matrix, Quaternion, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MH = os.path.join(ROOT, "out", "assets", "mh")      # unpacked MakeHuman asset packs
OUT = os.path.join(ROOT, "out", "assets")

HEIGHT = 1.75          # barefoot stature
MACRO = dict(gender=1.0, age=0.5, muscle=0.55, weight=0.5, proportions=0.5, height=0.5,
             cupsize=0.5, firmness=0.5, race=dict(asian=0.0, caucasian=1.0, african=0.0))
SKIN = "skins/young_caucasian_male/young_caucasian_male.mhmat"
ASSETS = [   # (MPFB asset type, file under MH)
    ("Eyes", "eyes/high-poly/high-poly.mhclo"),
    ("Eyebrows", "eyebrows/eyebrow001/eyebrow001.mhclo"),
    ("Eyelashes", "eyelashes/eyelashes01/eyelashes01.mhclo"),
    ("Teeth", "teeth/teeth_base/teeth_base.mhclo"),
    ("Hair", "hair/short04/short04.mhclo"),
    ("Clothes", "clothes/male_casualsuit06/male_casualsuit06.mhclo"),   # t-shirt and jeans
    ("Clothes", "clothes/shoes05/shoes05.mhclo"),
]

SHIRT = (0.060, 0.105, 0.115)   # linear RGB; the pack's t-shirt is white with a logo
HAIR_TINT = (0.60, 0.46, 0.36)   # the pack's black hair, towards dark brown
SKIN_BRIGHTNESS = -0.06
SEAT_H = 0.44          # seat top above the floor
SEAT_W, SEAT_D = 0.320, 0.245
HIP_Y = 0.14           # as mannequin("sit")
SINK = 0.018           # how far the seat presses into the buttocks
HAND_T = 0.011         # from a finger joint's centre to the skin under it
GRIP = Vector((0.275, 0.0, 0.80))   # middle of the hand slot, as hang_at in render_hq.py

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def rot(axis, deg):
    return Quaternion(axis, math.radians(deg))


# --- building ---------------------------------------------------------------------

def build():
    """A clothed, rigged figure standing on z = 0. Returns (rig, meshes)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # MPFB reads its own preferences, so it has to be enabled the normal way; nothing
    # is saved, the user's preferences stay as they were.
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService

    # MakeHuman's own height slider is not in metres: make one, measure it, make it again
    body = HumanService.create_human(macro_detail_dict=MACRO, scale=0.1)
    zs = [p.z for p in evaluated([body])[0][1]]
    scale = 0.1 * HEIGHT / (max(zs) - min(zs))
    bpy.data.objects.remove(body)
    body = HumanService.create_human(macro_detail_dict=MACRO, scale=scale)
    rig = HumanService.add_builtin_rig(body, "default")
    HumanService.set_character_skin(os.path.join(MH, SKIN), body, skin_type="ENHANCED_SSS")
    body.modifiers.new("Subdivision", "SUBSURF").levels = 1
    meshes = [body]
    for kind, f in ASSETS:
        meshes.append(HumanService.add_mhclo_asset(os.path.join(MH, f), body, asset_type=kind,
                                                   subdiv_levels=1, material_type="MAKESKIN"))
    recolour_shirt(meshes[-2].active_material)
    clean_alpha(meshes[5].active_material)
    for slot in body.material_slots:   # the studio lights are set for the stool and burn pale skin
        for n in slot.material.node_tree.nodes:
            if n.type == "GROUP" and "Brightness" in n.inputs:
                n.inputs["Brightness"].default_value = SKIN_BRIGHTNESS
    bpy.context.view_layer.update()
    return rig, meshes


def clean_alpha(mat):
    """Hair is a shell with an alpha texture. Fill the thin gaps between strands, which
    show the background through the outline, and take the pack's black to HAIR_TINT."""
    nt = mat.node_tree
    alpha = nt.nodes["Principled BSDF"].inputs["Alpha"]
    src = alpha.links[0].from_socket
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.interpolation_type = "SMOOTHSTEP"
    ramp.inputs["From Min"].default_value = 0.15
    ramp.inputs["From Max"].default_value = 0.45
    tint = nt.nodes["diffuseIntensity"]
    tint.blend_type = "MULTIPLY"
    tint.inputs["Color1"].default_value = (*HAIR_TINT, 1)
    nt.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2
    nt.links.new(src, ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], alpha)


def recolour_shirt(mat):
    """The suit is one texture, t-shirt in the top 42 %: paint that part a plain colour.
    The normal map still gives it its folds."""
    nt = mat.node_tree
    base = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src = base.links[0].from_socket
    uv = nt.nodes.new("ShaderNodeTexCoord")
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    top = nt.nodes.new("ShaderNodeMath")
    top.operation = "GREATER_THAN"
    top.inputs[1].default_value = 0.59
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["B"].default_value = (*SHIRT, 1)
    nt.links.new(uv.outputs["UV"], xyz.inputs[0])
    nt.links.new(xyz.outputs["Y"], top.inputs[0])
    nt.links.new(top.outputs[0], mix.inputs["Factor"])
    nt.links.new(src, mix.inputs["A"])
    nt.links.new(mix.outputs["Result"], base)


def evaluated(meshes):
    """Posed vertex positions of each mesh, as the armature leaves them: [(ob, [Vector])]."""
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    out = []
    for ob in meshes:
        ev = ob.evaluated_get(dg)
        out.append((ob, [ev.matrix_world @ v.co for v in ev.data.vertices]))
    return out


# --- posing: everything in armature space, which is world space here --------------

class Pose:
    def __init__(self, rig):
        self.rig = rig
        self.b = rig.pose.bones

    def upd(self):
        bpy.context.view_layer.update()

    def head(self, name):
        return self.b[name].head.copy()

    def reset(self, names):
        for n in names:
            self.b[n].matrix_basis = Matrix.Identity(4)
        self.upd()

    def turn(self, name, q):
        """Rotate a bone, and what hangs from it, by q about the bone's head."""
        pb = self.b[name]
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
        self.upd()

    def move(self, name, d):
        pb = self.b[name]
        pb.matrix = Matrix.Translation(d) @ pb.matrix
        self.upd()

    def aim(self, name, joint, target):
        """Swing a bone so that the joint further down the chain lands on the line to target."""
        h = self.head(name)
        self.turn(name, (self.head(joint) - h).rotation_difference(Vector(target) - h))

    def limb(self, upper, lower, end, target, pole):
        """Two-bone IK: put the head of `end` on target, the middle joint towards pole."""
        a = self.head(upper)
        l1 = (self.head(lower) - a).length
        l2 = (self.head(end) - self.head(lower)).length
        d = Vector(target) - a
        dist = min(d.length, 0.999 * (l1 + l2))
        u = d.normalized()
        w = Vector(pole) - u * u.dot(pole)
        w.normalize()
        along = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
        mid = a + u * along + w * math.sqrt(max(l1 * l1 - along * along, 0))
        self.aim(upper, lower, mid)
        self.aim(lower, end, a + u * dist)

    def keep_rest(self, name, q=Quaternion()):
        """Give a bone its rest orientation, turned by q, wherever its head is now."""
        pb = self.b[name]
        r = q.to_matrix() @ self.rig.data.bones[name].matrix_local.to_3x3()
        pb.matrix = Matrix.Translation(pb.head) @ r.to_4x4()
        self.upd()

    # hands: `fwd` runs from the wrist along the fingers, `palm` is the palm's normal
    def hand_frame(self, s):
        w = self.head("wrist" + s)
        f = (self.head("finger3-1" + s) - w).normalized()
        n = f.cross(self.head("finger2-1" + s) - self.head("finger5-1" + s))
        n = (n if s == ".L" else -n).normalized()
        return self.frame(f, n)

    @staticmethod
    def frame(f, n):
        f = Vector(f).normalized()
        n = (Vector(n) - f * f.dot(n)).normalized()
        return Matrix((f, n.cross(f), n)).transposed()

    def hand(self, s, fwd, palm):
        """Orient the hand; the forearm takes its share of the twist."""
        want = self.frame(fwd, palm)
        q = (want @ self.hand_frame(s).transposed()).to_quaternion()
        axis = (self.head("wrist" + s) - self.head("lowerarm01" + s)).normalized()
        tw = Quaternion((q.w, *(axis * axis.dot(Vector(q[1:]))))).normalized()
        ang = tw.angle if axis.dot(tw.axis) > 0 else -tw.angle
        ang = (ang + math.pi) % (2 * math.pi) - math.pi
        self.turn("lowerarm01" + s, Quaternion(axis, 0.3 * ang))
        self.turn("lowerarm02" + s, Quaternion(axis, 0.5 * ang))
        self.turn("wrist" + s, (want @ self.hand_frame(s).transposed()).to_quaternion())

    def curl(self, s, degs, thumb=0):
        """Bend the four fingers at their three joints, towards the palm, and bring the
        thumb in towards the forefinger."""
        fr = self.hand_frame(s)
        f, n = fr.col[0], fr.col[2]
        k = f.cross(n)
        for i in (2, 3, 4, 5):
            for j, a in enumerate(degs):
                self.turn(f"finger{i}-{j + 1}{s}", rot(k, a))
        t = self.b["finger1-1" + s]
        k = (t.tail - t.head).cross(f).normalized()
        for j, share in enumerate((1.0, 0.3, 0.3)):
            self.turn(f"finger1-{j + 1}{s}", rot(k, thumb * share))

    def arm_bones(self, s):
        return [n + s for n in ("clavicle", "shoulder01", "upperarm01", "upperarm02", "lowerarm01",
                                "lowerarm02", "wrist")] + \
               [f"finger{i}-{j}{s}" for i in range(1, 6) for j in range(1, 4)]


def sole(meshes):
    return min(p.z for _, pts in evaluated(meshes) for p in pts)


def pose_sit(rig, meshes):
    p = Pose(rig)
    floor = -SEAT_H
    ankle_h = p.head("foot.L").z - sole(meshes)

    # pelvis rolls back on the seat, the spine curves forward again to stay upright
    p.turn("root", rot(X, -14))
    for name, a in (("spine05", 5), ("spine04", 5), ("spine03", 4), ("spine02", 3), ("spine01", 1),
                    ("neck01", -2), ("head", -3)):
        p.turn(name, rot(X, a))

    hz = 0.09
    for _ in range(4):   # settle the hip height: the seat presses SINK into the figure
        mid = (p.head("upperleg01.L") + p.head("upperleg01.R")) / 2
        p.move("root", Vector((0, HIP_Y, hz)) - mid)
        for s, sx in ((".L", 1), (".R", -1)):
            p.reset([n + s for n in ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "foot")])
            p.limb("upperleg01" + s, "lowerleg01" + s, "foot" + s,
                   (sx * 0.17, -0.30, floor + ankle_h), (sx * 0.12, 0, 1))
            p.keep_rest("foot" + s, rot(Z, sx * 4))
        low = min(q.z for ob, pts in evaluated(meshes) for q in pts
                  if abs(q.x) < SEAT_W / 2 and 0.03 < q.y < SEAT_D)
        if abs(low + SINK) < 0.001:
            break
        hz += -SINK - low

    # hands resting on the thighs, palms down
    for s, sx in ((".L", 1), (".R", -1)):
        hip, knee = p.head("upperleg01" + s), p.head("lowerleg01" + s)
        thigh = (knee - hip).normalized()
        spot = hip + (knee - hip) * 0.52 + Vector((-sx * 0.01, 0, 0))   # under the palm
        fwd = (thigh + Vector((-sx * 0.25, 0, 0))).normalized()
        lift = 0.10
        for _ in range(4):
            p.reset(p.arm_bones(s))
            p.turn("clavicle" + s, rot(Y, sx * 3))
            wrist = spot - fwd * 0.07 + Z * lift
            p.limb("upperarm01" + s, "lowerarm01" + s, "wrist" + s, wrist, (sx * 0.45, 1, -0.3))
            p.hand(s, fwd, -Z + Vector((sx * 0.2, 0, 0)))
            p.curl(s, (5, 12, 8), thumb=12)
            # the lowest point of the hand should lie on the cloth of the thigh
            cloth = [q for q in evaluated(meshes[-2:-1])[0][1]   # the thigh, not the shirt above it
                     if q.y < hip.y - 0.10 and (q - hip).cross(thigh).length < 0.12]
            gap = 1.0   # between the cloth and the underside of the hand, measured at its joints
            for q in [p.head("wrist" + s)] + [p.b[f"finger{i}-{k}{s}"].tail for i in range(2, 6) for k in (1, 2, 3)] \
                    + [p.head(f"finger{i}-1{s}") for i in range(2, 6)]:
                under = [c.z for c in cloth if (c.x - q.x) ** 2 + (c.y - q.y) ** 2 < 0.012 ** 2]
                if under:
                    gap = min(gap, q.z - max(under) - HAND_T)
            if gap == 1.0 or abs(gap - 0.002) < 0.0015:
                break
            lift -= gap - 0.002
    return {}


def pose_carry(rig, meshes):
    p = Pose(rig)
    # feet closer together than the rest pose
    for s, sx in ((".L", 1), (".R", -1)):
        ankle = p.head("foot" + s)
        p.aim("upperleg01" + s, "foot" + s, (sx * 0.115, ankle.y + 0.01 * sx, ankle.z))
        p.keep_rest("foot" + s, rot(Z, sx * 3))
    p.move("root", Vector((0, 0, -sole(meshes))))
    mid = (p.head("upperleg01.L") + p.head("upperleg01.R")) / 2
    p.move("root", Vector((-mid.x, -mid.y, 0)))

    # the load pulls its shoulder down a little
    p.turn("spine04", rot(Y, 2.5))
    p.turn("spine02", rot(Y, 2.5))
    p.turn("neck02", rot(Y, -3))
    p.turn("head", rot(Z, -6))

    # free arm, relaxed
    s = ".R"
    sh = p.head("upperarm01" + s)
    p.limb("upperarm01" + s, "lowerarm01" + s, "wrist" + s, sh + Vector((-0.075, -0.05, -0.535)), (-0.2, 1, 0))
    p.hand(s, (0.02, -0.18, -1), (1, -0.25, 0))
    p.curl(s, (20, 28, 16), thumb=22)

    # carrying arm: the fingers pass under the bar above the hand slot, from outside
    s = ".L"
    wrist = GRIP + Vector((0.035, 0.0, 0.125))
    for _ in range(8):
        p.reset(p.arm_bones(s))
        p.turn("clavicle" + s, rot(Y, 8))
        p.limb("upperarm01" + s, "lowerarm01" + s, "wrist" + s, wrist, (0.15, 1, 0))
        p.hand(s, (0.10, 0, -1), (-1, 0, 0))
        p.curl(s, (82, 88, 35), thumb=30)
        # the slot's middle sits on the first finger bones, halfway along
        g = sum((p.head(f"finger{i}-1{s}") + p.head(f"finger{i}-2{s}") for i in (2, 3, 4, 5)), Vector()) / 8
        g += Vector((0, 0, -0.004))
        err = GRIP - g
        if err.length < 0.0005:
            break
        wrist += err
    print("GRIP at", [round(c, 4) for c in g], "wanted", list(GRIP), flush=True)
    return {"grip": list(g)}


# --- baking and saving ------------------------------------------------------------

def in_seat(x, y):
    """The seat's D outline, roughly: straight front edge at y = 0, round at the back."""
    hw = SEAT_W / 2
    if abs(x) > hw or not 0 < y < SEAT_D:
        return False
    return y <= SEAT_D - hw or (x / hw) ** 2 + ((y - (SEAT_D - hw)) / hw) ** 2 <= 1


def bake(rig, meshes, name, props, flatten=False):
    """Replace the rigged figure with plain posed meshes in a collection, and save."""
    for ob in meshes:
        for m in ob.modifiers:
            if m.type == "SUBSURF":
                m.levels = max(m.levels, m.render_levels)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    col = bpy.data.collections.new("human")
    bpy.context.scene.collection.children.link(col)
    for ob in meshes:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        me.transform(ob.matrix_world)
        if flatten:   # the seat is rigid: nothing goes through it
            for v in me.vertices:
                if v.co.z < 0.001 and in_seat(v.co.x, v.co.y):
                    v.co.z = 0.001 + 0.15 * max(v.co.z, -0.03)
        new = bpy.data.objects.new(ob.name.replace("Human.", "human_").replace("Human", "human_body"), me)
        col.objects.link(new)
    for ob in meshes + [rig]:
        bpy.data.objects.remove(ob)
    for k, v in props.items():
        col[k] = v
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.file.pack_all()
    path = os.path.join(OUT, f"human_{name}.blend")
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
    lo = [min(v.co[i] for o in col.objects for v in o.data.vertices) for i in range(3)]
    hi = [max(v.co[i] for o in col.objects for v in o.data.vertices) for i in range(3)]
    print("SAVED", path, "bounds", [round(c, 3) for c in lo], [round(c, 3) for c in hi], flush=True)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if not os.path.exists(os.path.join(MH, SKIN)):
        sys.exit("assets missing: run python3 scripts/get_human_assets.py first")
    for name in args or ("sit", "carry"):
        rig, meshes = build()
        props = {"sit": pose_sit, "carry": pose_carry}[name](rig, meshes)
        bake(rig, meshes, name, props, flatten=name == "sit")


main()
