# ALTAY - renkli OBJ/GLB, renderlar ve .blend sahnesi
# Once:     python altay.py <klasor>        (renksiz_STL ve _katman olusur)
# Sonra:    blender --background --factory-startup --python altay_blender.py -- <klasor>
# 1 Blender birimi = 1 mm. Burun +X'e bakar.
import bpy, math, sys, os, json, shutil
from mathutils import Vector, Euler

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__)
OUT = os.path.abspath(OUT)
STL_DIR = os.path.join(OUT, "renksiz_STL"); LAY = os.path.join(OUT, "_katman")
RENK_DIR = os.path.join(OUT, "renkli_OBJ"); GLB_DIR = os.path.join(OUT, "renkli_GLB")
for _d in (RENK_DIR, GLB_DIR):
    os.makedirs(_d, exist_ok=True)
    for _f in os.listdir(_d):
        if _f.lower().endswith((".obj", ".mtl", ".glb")): os.remove(os.path.join(_d, _f))
PLACE = json.load(open(os.path.join(LAY, "yerlesim.json")))

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'; sc.unit_settings.scale_length = 0.001
sc.unit_settings.length_unit = 'MILLIMETERS'

def mat(name, rgb, metal=0.0, rough=0.5):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1); m.metallic = metal; m.roughness = rough
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*rgb, 1)
        bsdf.inputs["Metallic"].default_value = metal
        bsdf.inputs["Roughness"].default_value = rough
    return m
# teslim edilen seri uretim aracindaki uc renk kamuflaj; paletler koyu metal, bandajlar siyah lastik
M_GREEN = mat("Kamuflaj_koyu_yesil", (0.045, 0.085, 0.028), 0.0, 0.6)
M_BROWN = mat("Kamuflaj_kahverengi", (0.115, 0.055, 0.026), 0.0, 0.6)
M_BLACK = mat("Kamuflaj_siyah", (0.012, 0.013, 0.011), 0.0, 0.6)
M_TRACK = mat("Palet_koyu_metal", (0.045, 0.045, 0.04), 0.5, 0.55)
M_RUBBER = mat("Lastik", (0.018, 0.018, 0.018), 0.0, 0.85)
M_GLASS = mat("Optik_cam", (0.02, 0.03, 0.05), 0.4, 0.05)

def load(path, name, m, loc=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]
    o.name = name; o.data.name = name
    o.data.materials.clear(); o.data.materials.append(m)
    o.location = loc
    for p in o.data.polygons: p.use_smooth = False
    return o

COLS = {"yesil": ("Yesil", M_GREEN), "kahve": ("Kahve", M_BROWN), "siyah": ("Siyah", M_BLACK), "palet": ("Palet", M_TRACK), "lastik": ("Lastik", M_RUBBER), "cam": ("Optik", M_GLASS)}
PARTS = {}                      # parca adi -> nesneler (yerlestirilmis konumda)
for pn in PLACE["names"]:
    PARTS[pn] = []
    for col, (cn, cm) in COLS.items():
        f = os.path.join(LAY, f"{pn}__{col}.stl")
        if os.path.exists(f): PARTS[pn].append(load(f, f"{pn}_{cn}", cm))
ALL = [o for objs in PARTS.values() for o in objs]
print("YUKLEME_OK")

def export(fname, objs):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.wm.obj_export(filepath=os.path.join(RENK_DIR, fname + ".obj"), export_selected_objects=True, export_materials=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(GLB_DIR, fname + ".glb"), export_format='GLB', use_selection=True)

export("0_altay_tamami", ALL)
for pn, objs in PARTS.items(): export(pn, objs)
print("OBJ_GLB_OK")

# ---------------- render ----------------
world = bpy.data.worlds.new("W"); sc.world = world; world.color = (0.75, 0.77, 0.80)
sc.render.film_transparent = False
try:
    sc.render.engine = 'BLENDER_EEVEE'
    world.use_nodes = True
    nt = world.node_tree; bg = nt.nodes.get("Background")
    grad = nt.nodes.new("ShaderNodeTexGradient"); tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); ramp = nt.nodes.new("ShaderNodeValToRGB")
    mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
    nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    ramp.color_ramp.elements[0].color = (0.30, 0.31, 0.32, 1)
    ramp.color_ramp.elements[1].color = (0.92, 0.94, 0.96, 1)
    bg.inputs["Strength"].default_value = 1.0
    for nm, rot, en in (("Gunes", (math.radians(45), math.radians(10), math.radians(-35)), 3.8),
                        ("Dolgu", (math.radians(65), 0, math.radians(150)), 1.3)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'SUN')); L.data.energy = en
        L.rotation_euler = rot; sc.collection.objects.link(L)
    sc.view_settings.view_transform = 'Standard'
except Exception as e:
    print("EEVEE yok, Workbench:", e); sc.render.engine = 'BLENDER_WORKBENCH'
# zemin (golge icin)
bpy.ops.mesh.primitive_plane_add(size=2000, location=(50, 0, -0.01))
zemin = bpy.context.active_object; zemin.name = "Zemin"
zemin.data.materials.append(mat("Zemin", (0.42, 0.42, 0.40), 0.0, 0.9))

camo = bpy.data.objects.new("Kamera", bpy.data.cameras.new("Kamera")); sc.collection.objects.link(camo); sc.camera = camo
camo.data.clip_start, camo.data.clip_end = 0.5, 20000

def shot(fname, loc, target, lens=85, ortho=None, res=(1600, 1000), ground=True):
    zemin.hide_render = not ground
    sc.render.resolution_x, sc.render.resolution_y = res
    camo.location = loc
    camo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: camo.data.type = 'ORTHO'; camo.data.ortho_scale = ortho
    else: camo.data.type = 'PERSP'; camo.data.lens = lens
    sc.render.filepath = os.path.join(OUT, fname); bpy.ops.render.render(write_still=True)

C = (60.0, 0.0, 16.0)               # modelin ortasi (mm)
CX = 68.3                           # namlu dahil boyun ortasi: duz gorunusler icin
shot("render_34.png", (210, -190, 120), C, lens=55)
shot("render_yan.png", (CX, -400, C[2] + 3), (CX, 0, C[2] + 3), ortho=162, res=(1800, 900), ground=False)
shot("render_on.png", (230, -60, 45), (85, 0, 18), lens=55, res=(1400, 1000))
shot("render_arka.png", (-90, 110, 60), (20, 0, 18), lens=55, res=(1400, 1000))
shot("render_kule.png", (95, -70, 75), (45, 0, 28), lens=60, res=(1400, 1000))
shot("render_palet.png", (55, -75, 12), (55, 0, 9), lens=60, res=(1400, 900))
shot("render_ust.png", (CX, 0, 400), (CX, 0, 0), ortho=162, res=(1400, 1000), ground=False)
def patlat(k):
    for pn, objs in PARTS.items():
        for o in objs: o.location = [k * v for v in PLACE["explode"][pn]]
patlat(1.0)
shot("render_parcalar.png", (150, -380, 260), (85, 0, 22), lens=40, res=(1800, 1100))
patlat(0.0)
for k in range(4):
    a = math.radians(90 * k)
    shot(f"kontrol_{90*k:03d}.png", (CX + 400 * math.cos(a), 400 * math.sin(a), C[2] + 5), (CX, 0, C[2] + 5),
         ortho=162, res=(1100, 700), ground=False)
print("RENDER_OK")

# ---------------- stand (8_stand.stl, tank yuvalara oturur) ----------------
_sp, _so = os.path.join(OUT, "stand_pocket.json"), os.path.join(OUT, "stand_olcu.json")
if all(os.path.exists(f) for f in (_sp, _so, os.path.join(STL_DIR, "8_stand.stl"))):
    SP, SO = json.load(open(_sp)), json.load(open(_so))
    stand = load(os.path.join(STL_DIR, "8_stand.stl"), "Stand", mat("Stand_antrasit", (0.035, 0.037, 0.04), 0.0, 0.55))
    M_RELIEF = mat("Stand_yazi_beyaz", (0.9, 0.9, 0.88), 0.0, 0.5)
    stand.data.materials.append(M_RELIEF)
    for p in stand.data.polygons:        # on yuzden disari cikan kabartma
        if min(stand.data.vertices[i].co.y for i in p.vertices) < -(SO["W"] / 2 + 0.2): p.material_index = 1
    SH = SO["H"] - SP["depth"]
    stand.location = (SP["xc"], 0, -SH)
    zemin.location.z = -SH - 0.01
    shot("render_stand.png", (234, -233.5, 101.1), (75, -1.1, 6.9), lens=55, res=(1600, 1000))  # namlu, anten ve OTS kadrajda
    shot("render_stand_on.png", (C[0], -330, 10), (C[0], 0, 6), lens=50, res=(1600, 700))
    zemin.location.z = -0.01
    stand.location.z = -SH
else:
    print("stand atlandi: 8_stand.stl, stand_pocket.json veya stand_olcu.json yok")


for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type != 'VIEW_3D': continue
        for sp in area.spaces:
            if sp.type != 'VIEW_3D': continue
            sp.clip_start, sp.clip_end = 0.5, 20000
            sp.shading.type = 'SOLID'; sp.shading.color_type = 'MATERIAL'
            r3 = sp.region_3d
            r3.view_location = C; r3.view_distance = 250
            r3.view_rotation = Euler((math.radians(65), 0.0, math.radians(35)), 'XYZ').to_quaternion()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "altay.blend"))
if os.path.exists(os.path.join(OUT, "altay.blend1")): os.remove(os.path.join(OUT, "altay.blend1"))
shutil.rmtree(LAY, ignore_errors=True)
print("BITTI")
