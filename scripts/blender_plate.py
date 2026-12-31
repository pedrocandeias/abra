"""The stool rendered into a real photograph. Run by scripts/render_scene.py:
    blender -b -P scripts/blender_plate.py -- job.json
The world is the HDRI measured where the photo was taken, so light and shadows
match; the camera stands where the photographer stood. Materials and the STL
loader come from blender_scene.py."""
import bpy, json, math, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
job = json.load(open(sys.argv[sys.argv.index("--") + 1]))
# the studio script's helpers, without running its shots
exec(open(os.path.join(HERE, "blender_scene.py")).read().split("\nfor shot in job")[0])


def plate(shot):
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
    sc.view_settings.view_transform = shot.get("view", "Standard")
    sc.view_settings.exposure = shot.get("exposure", 0)

    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(shot["hdri"])
    nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
    nt.nodes["Background"].inputs["Strength"].default_value = shot.get("strength", 1.0)

    mats = {
        "printed": material("petg", job["print_col"], 0.38, coat=0.2),
        "legs": material("wood", job["wood_col"], 0.55, wood=True),
        "feet": material("feet", job["foot_col"], 0.6),
    }
    # the ground plane stands a little above the feet, so they sit in the grass
    floor = shot["floor_z"] + shot.get("sink", 0)
    for it in shot["items"]:
        obs = [load(f, mats[part], (0, 0, 0)) for part, f in it["files"].items()]
        # turn about the vertical, tip over if asked, then stand at `at` on the ground
        m = Matrix.Translation(Vector(it.get("at", (0, 0, 0)))) \
            @ Matrix.Rotation(math.radians(it.get("turn", 0)), 4, "Z") \
            @ Matrix.Rotation(math.radians(it.get("tip", 0)), 4, "X")
        for o in obs:
            o.matrix_world = m @ o.matrix_world
        if it.get("drop"):   # lay it on the ground
            bpy.context.view_layer.update()
            low = min((o.matrix_world @ Vector(c)).z for o in obs for c in o.bound_box)
            for o in obs:
                o.location.z += floor - low
    if shot.get("human"):   # the figure sits on the first stool and turns with it
        col = human(shot["human"], (0, 0, 0))
        if col:
            m = Matrix.Rotation(math.radians(shot["items"][0].get("turn", 0)), 4, "Z")
            for o in col.objects:
                o.matrix_world = m @ o.matrix_world

    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, floor))
    bpy.context.object.is_shadow_catcher = True

    # Blender maps the centre column of an equirectangular image to +X and its
    # u = 0.75 column to -Y. The photo looks toward column `pano_u` of the HDRI.
    a = (shot["pano_u"] - 0.5) * 2 * math.pi
    fwd = Vector((math.cos(a), -math.sin(a), 0))
    right = Vector((fwd.y, -fwd.x, 0))
    p = math.radians(shot["pitch"])
    look = fwd * math.cos(p) + Vector((0, 0, math.sin(p)))
    cam = bpy.data.cameras.new("cam")
    cam.sensor_width, cam.lens = 36, shot["lens"]
    cam.sensor_fit = "HORIZONTAL"
    cam.clip_end = 500
    # crop = [centre x, centre y, share of the width] of the photo: the same view
    # through a longer lens, shifted
    cx, cy, fr = shot.get("crop", (0.5, 0.5, 1.0))
    cam.lens = shot["lens"] / fr
    cam.shift_x = (cx - 0.5) / fr
    cam.shift_y = (0.5 - cy) * shot["photo_aspect"] / fr
    co = bpy.data.objects.new("cam", cam)
    co.location = (Vector(shot["subject"]) - fwd * shot["dist"] + right * shot.get("side", 0))
    co.location.z = floor + shot["eye"]
    co.rotation_mode = "QUATERNION"
    co.rotation_quaternion = (-look).to_track_quat("Z", "Y")
    sc.collection.objects.link(co)
    sc.camera = co
    sc.render.filepath = shot["out"]
    bpy.ops.render.render(write_still=True)


for shot in job["shots"]:
    plate(shot)
    print("RENDERED", shot["out"], flush=True)
