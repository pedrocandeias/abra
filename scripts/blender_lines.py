"""Line views for the drawings. Run by scripts/drawing.py:
    blender -b -P scripts/blender_lines.py -- job.json
Each view is an orthographic picture of STL files (millimetres), drawn by
Freestyle: outlines and creases in black over flat fills. A view names the
window it shows in the plane of the paper, so the picture maps to millimetres;
line widths are millimetres on the paper."""
import bpy, json, math, sys
from mathutils import Vector

job = json.load(open(sys.argv[sys.argv.index("--") + 1]))
# view direction (from the model toward the camera), and the model axes that run
# to the right and up on the paper
DIRS = {"front": ((0, -1, 0), 0, 2), "back": ((0, 1, 0), 0, 2), "right": ((1, 0, 0), 1, 2),
        "top": ((0, 0, 1), 0, 1)}


def flat(name, hexcol):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); o = nt.nodes.new("ShaderNodeOutputMaterial")
    c = [int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    e.inputs[0].default_value = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
                                 for x in c] + [1]
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def view(v):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    for f, col in v["files"]:
        bpy.ops.wm.stl_import(filepath=f, global_scale=0.001)
        ob = bpy.context.selected_objects[0]
        ob.data.materials.append(flat("m", col))
    d, ua, va = DIRS[v["dir"]]
    u0, u1, v0, v1 = v["window"]
    if v["dir"] == "back":          # seen from behind, +X runs to the left
        u0, u1 = -u1, -u0
    w, h = (u1 - u0) / 1000, (v1 - v0) / 1000
    centre = Vector((0, 0, 0))
    centre[ua] = (v["window"][0] + v["window"][1]) / 2000
    centre[va] = (v0 + v1) / 2000
    cam = bpy.data.cameras.new("c"); cam.type = "ORTHO"
    cam.ortho_scale = max(w, h); cam.clip_start = 0.01; cam.clip_end = 50
    co = bpy.data.objects.new("c", cam)
    dv = Vector(d)
    co.location = centre + dv * 5
    right = Vector((0, 0, 0)); right[ua] = -1 if v["dir"] == "back" else 1
    up = Vector((0, 0, 0)); up[va] = 1
    from mathutils import Matrix
    co.rotation_mode = "QUATERNION"
    co.rotation_quaternion = Matrix((right, up, dv)).transposed().to_quaternion()
    sc.collection.objects.link(co); sc.camera = co
    px = v["px_per_mm"]
    sc.render.resolution_x, sc.render.resolution_y = round(w * 1000 * px), round(h * 1000 * px)
    sc.render.use_freestyle = True
    sc.render.line_thickness = v.get("line", 0.3) * v["paper_px"]
    vl = bpy.context.view_layer
    fs = vl.freestyle_settings
    fs.crease_angle = math.radians(140)
    ls = fs.linesets.new("l") if not fs.linesets else fs.linesets[0]
    ls.select_silhouette = ls.select_border = ls.select_crease = True
    ls.select_external_contour = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("ink")
    ls.linestyle.color = (0.09, 0.11, 0.12)
    ls.linestyle.thickness = v.get("line", 0.3) * v["paper_px"]
    sc.render.filepath = v["out"]
    bpy.ops.render.render(write_still=True)


for v in job["views"]:
    view(v)
    print("DREW", v["out"], flush=True)
