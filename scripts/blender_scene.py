"""Studio renders in Blender. Run by scripts/render_hq.py:
    blender -b -P scripts/blender_scene.py -- job.json
Lengths are metres here (the STL files are millimetres, scaled on import)."""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector

job = json.load(open(sys.argv[sys.argv.index("--") + 1]))


def lin(hexcol):
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1]


def material(name, colour, rough, coat=0.0, wood=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(colour)
    b.inputs["Roughness"].default_value = rough
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.25
    if wood:   # grain: noise stretched along the legs, which stand near vertical
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (260, 260, 9)
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 6
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.3
        ramp.color_ramp.elements[0].color = lin(job["wood_dark"])
        ramp.color_ramp.elements[1].position = 0.7
        ramp.color_ramp.elements[1].color = lin(colour)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


def smooth(ob, angle=35):
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    try:
        me.set_sharp_from_angle(angle=math.radians(angle))
    except Exception:
        pass


def load(path, mat, at):
    bpy.ops.wm.stl_import(filepath=path, global_scale=0.001)
    ob = bpy.context.selected_objects[0]
    bpy.ops.object.transform_apply(scale=True)
    smooth(ob)
    ob.data.materials.append(mat)
    ob.location = at
    return ob


def capsule(parts, a, b, ra, rb=None):
    rb = ra if rb is None else rb
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=ra, radius2=rb, depth=d.length,
                                    location=(a + b) / 2)
    ob = bpy.context.object
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    parts.append(ob)
    for p, r in ((a, ra), (b, rb)):
        blob(parts, p, (r, r, r))


def blob(parts, at, radii):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1, location=at)
    ob = bpy.context.object
    ob.scale = radii
    parts.append(ob)


def mannequin(pose, mat, o=(0, 0, 0)):
    """A plain jointed figure, 1.75 m tall, facing -Y. `o` is the point on the floor
    under the pelvis when standing, or the seat reference when sitting."""
    P = []
    o = Vector(o)
    def limb(pts, radii):
        for i in range(len(pts) - 1):
            capsule(P, o + Vector(pts[i]), o + Vector(pts[i + 1]), radii[i], radii[i + 1])
    if pose == "sit":   # origin: seat top at the spine, floor 0.44 below
        hip, zs = 0.14, 0.10
        blob(P, o + Vector((0, hip + 0.01, zs + 0.02)), (0.175, 0.12, 0.115))
        limb([(0, hip + 0.01, zs + 0.05), (0, hip - 0.01, zs + 0.33)], [0.125, 0.135])
        blob(P, o + Vector((0, hip - 0.015, zs + 0.36)), (0.185, 0.115, 0.15))
        limb([(0, hip - 0.02, zs + 0.47), (0, hip - 0.035, zs + 0.57)], [0.055, 0.05])
        blob(P, o + Vector((0, hip - 0.05, zs + 0.69)), (0.085, 0.1, 0.115))
        for s in (-1, 1):
            limb([(s*0.095, hip, zs), (s*0.125, -0.285, 0.075), (s*0.135, -0.255, -0.36)],
                 [0.08, 0.058, 0.04])
            limb([(s*0.135, -0.235, -0.403), (s*0.15, -0.43, -0.41)], [0.037, 0.03])
            limb([(s*0.215, hip - 0.02, zs + 0.43), (s*0.235, 0.03, zs + 0.15),
                  (s*0.15, -0.17, 0.155)], [0.05, 0.04, 0.03])
            blob(P, o + Vector((s*0.14, -0.225, 0.15)), (0.04, 0.055, 0.022))
    else:               # standing, carrying on the right (+X) side
        blob(P, o + Vector((0, 0, 0.95)), (0.175, 0.115, 0.115))
        limb([(0, 0, 0.98), (0, 0, 1.26)], [0.125, 0.135])
        blob(P, o + Vector((0, 0, 1.29)), (0.185, 0.115, 0.15))
        limb([(0, 0, 1.40), (0, -0.01, 1.50)], [0.055, 0.05])
        blob(P, o + Vector((0, -0.02, 1.62)), (0.085, 0.1, 0.115))
        for s in (-1, 1):
            limb([(s*0.095, 0, 0.92), (s*0.105, -0.01, 0.50), (s*0.11, 0.01, 0.085)],
                 [0.08, 0.058, 0.04])
            limb([(s*0.11, 0.03, 0.037), (s*0.125, -0.17, 0.03)], [0.037, 0.03])
        limb([(0.215, 0, 1.38), (0.255, 0.01, 1.10), (0.275, 0, 0.855)], [0.05, 0.04, 0.03])
        blob(P, o + Vector((0.275, 0, 0.80)), (0.026, 0.045, 0.055))
        limb([(-0.215, 0, 1.38), (-0.25, 0.02, 1.10), (-0.24, -0.04, 0.86)], [0.05, 0.04, 0.03])
        blob(P, o + Vector((-0.24, -0.05, 0.80)), (0.026, 0.04, 0.055))
    bpy.ops.object.select_all(action="DESELECT")
    for p in P:
        p.select_set(True)
    bpy.context.view_layer.objects.active = P[0]
    bpy.ops.object.join()
    ob = bpy.context.object
    bpy.ops.object.shade_smooth()
    ob.data.materials.append(mat)
    return ob


def human(pose, at):
    """The realistic figure made by scripts/make_human.py, placed as mannequin() is.
    Returns None when it has not been built."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "out", "assets", f"human_{pose}.blend")
    if not os.path.exists(path):
        return None
    with bpy.data.libraries.load(path) as (src, dst):
        dst.collections = ["human"]
    col = dst.collections[0]
    bpy.context.scene.collection.children.link(col)
    for ob in col.objects:
        ob.location = at
    return col


def light(name, az, el, dist, power, size, target):
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    L = bpy.data.lights.new(name, "AREA")
    L.energy, L.size = power, size
    ob = bpy.data.objects.new(name, L)
    ob.location = Vector(target) + d * dist
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    bpy.context.collection.objects.link(ob)


def build(shot):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = shot["samples"]
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = shot["res"]
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (1, 1, 1, 1)
    bg.inputs[1].default_value = 0.45

    mats = {
        "printed": material("petg", job["print_col"], 0.38, coat=0.2),
        "legs": material("wood", job["wood_col"], 0.55, wood=True),
        "feet": material("feet", job["foot_col"], 0.6),
    }
    # section views give each printed body its own colour
    for part, col in job.get("body_cols", {}).items():
        mats[part] = material(part, col, 0.45, coat=0.1)
    for it in shot["items"]:
        obs = [load(f, mats[part], it.get("at", (0, 0, 0))) for part, f in it["files"].items()]
        if "hang_at" in it:   # hang the closed stool from its hand slot at this point
            top = max((o.matrix_world @ Vector(c)).z for o in obs if o.data.materials[0] == mats["printed"]
                      for c in o.bound_box)
            grip = Vector((0, it["grip_y"], top - it["grip_drop"]))
            for o in obs:
                o.location = Vector(it["hang_at"]) - grip
    if shot.get("human"):
        at = shot.get("human_at", (0, 0, 0))
        if not human(shot["human"], at):
            mannequin(shot["human"], material("figure", job["figure_col"], 0.75), at)
    if shot.get("bed"):
        bpy.ops.mesh.primitive_plane_add(size=0.256, location=(0, 0, shot["floor_z"] + 0.0005))
        bpy.context.object.data.materials.append(material("bed", "#2b2b2b", 0.5))

    bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, shot["floor_z"]))
    bpy.context.object.is_shadow_catcher = True

    c = shot["cam"]
    az, el = math.radians(c["az"]), math.radians(c["el"])
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam = bpy.data.cameras.new("cam")
    cam.lens = c.get("lens", 70)
    cam.clip_end = 100
    co = bpy.data.objects.new("cam", cam)
    co.location = Vector(c["target"]) + d * c["dist"]
    co.rotation_mode = "QUATERNION"
    co.rotation_quaternion = d.to_track_quat("Z", "Y")
    sc.collection.objects.link(co)
    sc.camera = co

    k = shot.get("light", 1.0)
    reach = max(2.0, c["dist"] * 0.8)
    light("key", az + math.radians(40), math.radians(50), reach, 70 * k * (reach / 2) ** 2, 1.6 * reach / 2, c["target"])
    light("fill", az - math.radians(60), math.radians(20), reach, 22 * k * (reach / 2) ** 2, 2.0 * reach / 2, c["target"])
    light("rim", az + math.radians(165), math.radians(60), reach, 35 * k * (reach / 2) ** 2, 1.0 * reach / 2, c["target"])
    sc.render.filepath = shot["out"]
    bpy.ops.render.render(write_still=True)


for shot in job["shots"]:
    build(shot)
    print("RENDERED", shot["out"], flush=True)
