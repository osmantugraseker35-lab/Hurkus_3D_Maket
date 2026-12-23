# renkli OBJ/GLB, renderlar ve .blend sahnesi
# Once:  python <ad>.py <klasor>     (renksiz_STL ve _katman olusur)
# Sonra: blender --background --factory-startup --python <ad>_blender.py -- <klasor>
# 1 Blender birimi = 1 mm. Burun +X'e bakar.
import bpy, math, sys, os, re, json, shutil
from mathutils import Vector, Euler, Matrix

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__)
OUT = os.path.abspath(OUT)
LAY = os.path.join(OUT, "_katman")
RENK_DIR = os.path.join(OUT, "renkli_OBJ"); GLB_DIR = os.path.join(OUT, "renkli_GLB")
for _d in (RENK_DIR, GLB_DIR):
    os.makedirs(_d, exist_ok=True)
    for _f in os.listdir(_d):
        if _f.lower().endswith((".obj", ".mtl", ".glb")): os.remove(os.path.join(_d, _f))
Y = json.load(open(os.path.join(LAY, "yerlesim.json")))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

def mat(name, rgb, metal=0.0, rough=0.45):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1); m.metallic = metal; m.roughness = rough
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m

OZEL = {"gumus": (0.75, 0.3), "cam": (0.5, 0.08), "siyah": (0.0, 0.55)}
def renk_mat(ad):
    me, ro = OZEL.get(ad, (0.0, 0.42))
    return mat(ad, Y["renkler"][ad], me, ro)

def load(path, name, m):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.name = name; o.data.name = name
    o.data.materials.clear(); o.data.materials.append(m)
    # keskin kenarlar keskin, yuzeyler puruzsuz golgelensin
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
    return o

PARTS = {}
for pn, ks in Y["katman"].items():
    PARTS[pn] = [load(os.path.join(LAY, f), f"{pn}_{r}" if i else pn, renk_mat(r)) for i, (f, r) in enumerate(ks)]
STAND = [o for pn in Y["stand"] for o in PARTS[pn]]
UCAK = [o for pn, objs in PARTS.items() if pn not in Y["stand"] for o in objs]
ALL = UCAK + STAND
print("YUKLEME_OK")

def export(fname, objs):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=os.path.join(RENK_DIR, fname + ".obj"), export_selected_objects=True, export_materials=True,
                          export_uv=False)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB_DIR, fname + ".glb"), export_format='GLB', use_selection=True)

export(Y["dosya"], UCAK)
for pn, objs in PARTS.items(): export(pn, objs)
# OBJ dosyalari kuculsun: 0.001 mm yeter
for f in os.listdir(RENK_DIR):
    if not f.endswith(".obj"): continue
    p = os.path.join(RENK_DIR, f)
    s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8", newline="\n").write(re.sub(r"(\.\d{3})\d+", r"\1", s))
print("OBJ_GLB_OK")

# ---------------- render ----------------
sc.render.engine = 'BLENDER_EEVEE'
world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs["Color"].default_value = (0.55, 0.58, 0.62, 1); bg.inputs["Strength"].default_value = 0.9
for nm, rot, en in (("Gunes", (math.radians(42), math.radians(12), math.radians(-30)), 2.8),
                    ("Dolgu", (math.radians(62), 0, math.radians(145)), 1.1)):
    L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN')); L.data.energy = en
    L.rotation_euler = rot; sc.collection.objects.link(L)
    L.data.use_shadow = nm == "Gunes"           # zeminde tek golge
sc.view_settings.view_transform = 'Standard'
sc.render.image_settings.compression = 100
sc.render.image_settings.color_mode = 'RGB'
camo = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); sc.collection.objects.link(camo); sc.camera = camo
camo.data.clip_start, camo.data.clip_end = 0.5, 20000

# ucagin tek basina gorundugu karelerde tekerler zemine bassin, golge dussun
bpy.ops.mesh.primitive_plane_add(size=6000, location=(-76, 0, Y["zemin"] - 0.15))
zemin = bpy.context.active_object; zemin.name = "Zemin"
zemin.data.materials.append(mat("Zemin", (0.42, 0.42, 0.40), 0.0, 0.9))

def shot(fname, yon, objs, res=(1600, 1000), ortho=False, pay=1.06, ust=(0, 0, 1), yer=False):
    """yon: kameranin durdugu dogrultu; objs'un tamami kadraja sigar"""
    for o in list(bpy.data.objects):
        if o.type == 'MESH': o.hide_render = o not in objs and not (yer and o == zemin)
    sc.render.resolution_x, sc.render.resolution_y = res
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    d = Vector(yon).normalized()
    r = (-d).cross(Vector(ust)).normalized(); u = r.cross(-d)
    xs = [p.dot(r) for p in pts]; ys = [p.dot(u) for p in pts]; zs = [p.dot(d) for p in pts]
    c = r * (min(xs) + max(xs)) / 2 + u * (min(ys) + max(ys)) / 2 + d * (min(zs) + max(zs)) / 2
    asp = res[0] / res[1]
    if ortho:
        camo.data.type = 'ORTHO'
        w = max(xs) - min(xs); h = max(ys) - min(ys)
        camo.data.ortho_scale = pay * (max(w, h * asp) if asp >= 1 else max(w / asp, h))
        dist = 800
    else:
        camo.data.type = 'PERSP'; camo.data.lens = 70
        th = 18 / 70; tv = th / asp
        dist = max(max(abs((p - c).dot(r)) / th, abs((p - c).dot(u)) / tv) * pay + (p - c).dot(d) for p in pts)
    camo.location = c + d * dist
    camo.rotation_euler = Matrix((r, u, d)).transposed().to_euler()
    sc.render.filepath = os.path.join(OUT, fname); bpy.ops.render.render(write_still=True)

shot("render_34_on.png", (1, 0.75, 0.42), UCAK, yer=True)
shot("render_34_sag.png", (0.8, -1, 0.3), UCAK, yer=True)
shot("render_34_arka.png", (-1, 0.7, 0.5), UCAK, yer=True)
shot("render_yan.png", (0, -1, 0.1), UCAK, res=(1800, 800), ortho=True, yer=True)
shot("render_on.png", (1, 0, 0.1), UCAK, res=(1800, 700), ortho=True, yer=True)
shot("render_ust.png", (0, 0, 1), UCAK, res=(1500, 1300), ortho=True, ust=(1, 0, 0))
shot("render_alt.png", (0, 0, -1), UCAK, res=(1500, 1300), ortho=True, ust=(1, 0, 0))

def yakin(fname, yon, merkez, gen):
    for o in list(bpy.data.objects):
        if o.type == 'MESH': o.hide_render = o not in UCAK
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
    d = Vector(yon).normalized()
    r = (-d).cross(Vector((0, 0, 1))).normalized(); u = r.cross(-d)
    camo.data.type = 'ORTHO'; camo.data.ortho_scale = gen
    camo.location = Vector(merkez) + d * 800
    camo.rotation_euler = Matrix((r, u, d)).transposed().to_euler()
    sc.render.filepath = os.path.join(OUT, fname); bpy.ops.render.render(write_still=True)

yakin("render_yakin_1.png", *((0.55, -1, 0.3), (-30.0, -4.0, 0.0), 52))
yakin("render_yakin_2.png", *((-0.15, -1, 0.55), (-68.0, -4.0, 6.0), 56))

# stand: tekerler yuvalarda
zemin.location.z = min((o.matrix_world @ v.co).z for o in STAND for v in o.data.vertices) - 0.01
shot("render_stand.png", (1, -0.75, 0.22), ALL, pay=1.08, yer=True)
shot("render_stand_on.png", (0, -1, 0.1), ALL, res=(1600, 900), yer=True)

# patlatilmis gorunum
for pn, objs in PARTS.items():
    for o in objs: o.location = Y["patlat"][pn]
shot("render_parcalar.png", (0.55, -1, 0.8), ALL, res=(1600, 1120))
for o in ALL: o.location = (0, 0, 0)

# montaj: her gecme icin yarim kesit, izgara halinde
KES = []
AC = [mat("kesit_pimli", (0.75, 0.22, 0.03)), mat("kesit_soketli", (0.10, 0.28, 0.55)), mat("kesit_soketli2", (0.20, 0.45, 0.20))]
n = len(Y["kesit_ad"]); kol = 3
boy = max(k[3] for k in Y["kesit"]) * 2.6 + 3
say = {}
for f, i, pimli, yari in Y["kesit"]:
    j = 0 if pimli else 1 + say.get(i, 0)
    if not pimli: say[i] = say.get(i, 0) + 1
    o = load(os.path.join(LAY, f), f[:-4], AC[min(j, 2)])
    o.location = ((i % kol) * boy, 0, -(i // kol) * boy)
    KES.append(o)
M_YAZI = mat("etiket", (0.02, 0.02, 0.02))
for i, ad in enumerate(Y["kesit_ad"]):
    t = bpy.data.curves.new(ad, 'FONT'); t.body = ad; t.size = boy * 0.065; t.align_x = 'CENTER'
    o = bpy.data.objects.new("etiket_" + ad, t); sc.collection.objects.link(o)
    o.location = ((i % kol) * boy, -1, -(i // kol) * boy - boy * 0.47)
    o.rotation_euler = (math.radians(90), 0, 0); t.materials.append(M_YAZI)
    bpy.context.view_layer.objects.active = o
    for q in list(bpy.data.objects): q.select_set(q == o)
    bpy.ops.object.convert(target='MESH'); KES.append(bpy.context.active_object)
bg.inputs["Color"].default_value = (0.85, 0.86, 0.88, 1)
satir = (n + kol - 1) // kol
shot("render_montaj.png", (0, -1, 0), KES, res=(1500, 500 * satir), ortho=True, pay=1.05)
for o in KES: bpy.data.objects.remove(o)
bpy.data.objects.remove(zemin)
for o in ALL: o.hide_render = False
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type != 'VIEW_3D': continue
        for sp in area.spaces:
            if sp.type != 'VIEW_3D': continue
            sp.clip_start, sp.clip_end = 0.5, 20000
            sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'
            r3 = sp.region_3d
            r3.view_location = Y["merkez"]; r3.view_distance = Y["boy"] * 1.7
            r3.view_rotation = Euler((math.radians(65), 0.0, math.radians(35)), 'XYZ').to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, Y["ad"] + ".blend"), compress=True)
shutil.rmtree(LAY, ignore_errors=True)
print("BITTI")
