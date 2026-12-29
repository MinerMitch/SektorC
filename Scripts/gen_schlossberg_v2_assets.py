
import bpy, bmesh, math, os, random

OUT_DIR = r"D:\SektorC\Assets\Requisiten_Schlossberg_v2"
os.makedirs(OUT_DIR, exist_ok=True)

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def get_mat(name, color, rough=0.8, metal=0.0):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name=name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (color[0], color[1], color[2], 1.0)
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
    return m

def add_box(bm, cx, cy, cz, sx, sy, sz, mat_idx=0, bevel=0.0):
    verts = []
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    for dx in (-hx, hx):
        for dy in (-hy, hy):
            for dz in (-hz, hz):
                verts.append(bm.verts.new((cx + dx, cy + dy, cz + dz)))
    # 0:---, 1:--+, 2:-+-, 3:-++, 4:+--, 5:+-+, 6:++-, 7:+++
    faces_idx = [
        (0, 2, 3, 1), # -X
        (4, 5, 7, 6), # +X
        (0, 1, 5, 4), # -Y
        (2, 6, 7, 3), # +Y
        (0, 4, 6, 2), # -Z
        (1, 3, 7, 5), # +Z
    ]
    new_faces = []
    for fi in faces_idx:
        f = bm.faces.new([verts[i] for i in fi])
        f.material_index = mat_idx
        new_faces.append(f)
    return new_faces

def add_tapered_box(bm, cx, cy, z0, z1, sx0, sy0, sx1, sy1, mat_idx=0):
    v = [
        bm.verts.new((cx - sx0*0.5, cy - sy0*0.5, z0)),
        bm.verts.new((cx - sx1*0.5, cy - sy1*0.5, z1)),
        bm.verts.new((cx - sx0*0.5, cy + sy0*0.5, z0)),
        bm.verts.new((cx - sx1*0.5, cy + sy1*0.5, z1)),
        bm.verts.new((cx + sx0*0.5, cy - sy0*0.5, z0)),
        bm.verts.new((cx + sx1*0.5, cy - sy1*0.5, z1)),
        bm.verts.new((cx + sx0*0.5, cy + sy0*0.5, z0)),
        bm.verts.new((cx + sx1*0.5, cy + sy1*0.5, z1)),
    ]
    for fi in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
        f = bm.faces.new([v[i] for i in fi])
        f.material_index = mat_idx

def add_cyl(bm, cx, cy, z0, z1, r0, r1=None, segs=12, mat_idx=0, cap_top=True, cap_bot=True):
    if r1 is None:
        r1 = r0
    bot = []
    top = []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        bot.append(bm.verts.new((cx + ca * r0, cy + sa * r0, z0)))
        top.append(bm.verts.new((cx + ca * r1, cy + sa * r1, z1)))
    for i in range(segs):
        j = (i + 1) % segs
        f = bm.faces.new((bot[i], bot[j], top[j], top[i]))
        f.material_index = mat_idx
    if cap_bot:
        f = bm.faces.new(list(reversed(bot)))
        f.material_index = mat_idx
    if cap_top:
        f = bm.faces.new(top)
        f.material_index = mat_idx

def box_project_uv(bm, scale=1.0):
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale, co.y * scale
            elif ax >= ay:
                u, v = co.y * scale, co.z * scale
            else:
                u, v = co.x * scale, co.z * scale
            loop[uv_layer].uv = (u, v)

def finish_and_export(name, bm, mats):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_project_uv(bm, scale=0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for m in mats:
        obj.data.materials.append(m)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    out_fbx = os.path.join(OUT_DIR, f"{name}.fbx")
    bpy.ops.export_scene.fbx(
        filepath=out_fbx,
        use_selection=True,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Y',
        axis_up='Z',
        mesh_smooth_type='FACE',
        use_mesh_modifiers=True,
    )
    print(f"EXPORTED {name}: verts={len(mesh.vertices)} polys={len(mesh.polygons)} -> {out_fbx}")

# ----------------------------------------------------------------------
# 1. SM_Stuetzmauer_Schlossberg (2.0m x 0.68m, +2.85m high, -2.2m foundation)
# ----------------------------------------------------------------------
clear_scene()
rng = random.Random(101)
bm = bmesh.new()
mats = [
    get_mat("M_Mauer_Moertel", (0.18, 0.17, 0.16), 0.92),
    get_mat("M_Mauer_Porphyr_Braun", (0.28, 0.19, 0.17), 0.88),
    get_mat("M_Mauer_Porphyr_Grau", (0.24, 0.23, 0.22), 0.88),
    get_mat("M_Mauer_Abdeckplatte", (0.34, 0.31, 0.28), 0.82),
]
# Tapered core with deep slope foundation
add_tapered_box(bm, 0.0, 0.0, -2.20, 2.74, 2.02, 0.72, 2.02, 0.54, mat_idx=0)
# Course-laid protruding Chemnitzer Porphyr / Bruchstein blocks on both faces (-0.4 to +2.70)
z = -0.35
course = 0
while z < 2.66:
    ch = rng.uniform(0.22, 0.32)
    if z + ch > 2.72:
        ch = 2.72 - z
    t = max(0.0, min(1.0, (z + 2.20) / 4.94))
    half_y = (0.72 * (1 - t) + 0.54 * t) * 0.5
    x = -0.99
    if course % 2 == 1:
        x -= 0.14
    while x < 0.98:
        bw = rng.uniform(0.32, 0.58)
        x0 = max(-1.00, x)
        x1 = min(1.00, x + bw - 0.018)
        if x1 - x0 > 0.10:
            for side in (-1.0, 1.0):
                depth = rng.uniform(0.04, 0.085)
                mi = 1 if rng.random() < 0.58 else 2
                add_box(bm, (x0+x1)*0.5, side*(half_y + depth*0.35), z + ch*0.5, x1-x0, depth, ch - 0.018, mat_idx=mi)
        x += bw
    z += ch
    course += 1
# Subtle end buttress/pilaster at x = -0.96 so segments rhythmically articulate
add_tapered_box(bm, -0.94, 0.0, -2.20, 2.74, 0.22, 0.80, 0.20, 0.62, mat_idx=2)
# Projecting sandstone/porphyr coping slabs on top
for i in range(4):
    cx = -0.75 + i * 0.50
    add_box(bm, cx, 0.0, 2.83, 0.492, 0.66, 0.16, mat_idx=3)
finish_and_export("SM_Stuetzmauer_Schlossberg", bm, mats)

# ----------------------------------------------------------------------
# 2. SM_Mauer_Bruchstein_Park (2.0m x 0.48m, +0.96m high, -1.4m foundation)
# ----------------------------------------------------------------------
clear_scene()
rng = random.Random(202)
bm = bmesh.new()
mats = [
    get_mat("M_Mauer_Moertel", (0.18, 0.17, 0.16), 0.92),
    get_mat("M_Mauer_Porphyr_Braun", (0.28, 0.19, 0.17), 0.88),
    get_mat("M_Mauer_Porphyr_Grau", (0.24, 0.23, 0.22), 0.88),
    get_mat("M_Mauer_Abdeckplatte", (0.34, 0.31, 0.28), 0.82),
]
add_tapered_box(bm, 0.0, 0.0, -1.40, 0.86, 2.02, 0.50, 2.02, 0.44, mat_idx=0)
z = -0.25
course = 0
while z < 0.82:
    ch = rng.uniform(0.16, 0.23)
    if z + ch > 0.85:
        ch = 0.85 - z
    x = -0.99 - (0.10 if course % 2 else 0.0)
    while x < 0.98:
        bw = rng.uniform(0.26, 0.48)
        x0, x1 = max(-1.00, x), min(1.00, x + bw - 0.015)
        if x1 - x0 > 0.08:
            for side in (-1.0, 1.0):
                depth = rng.uniform(0.03, 0.065)
                mi = 2 if rng.random() < 0.55 else 1
                add_box(bm, (x0+x1)*0.5, side*(0.225 + depth*0.35), z + ch*0.5, x1-x0, depth, ch - 0.014, mat_idx=mi)
        x += bw
    z += ch
    course += 1
for i in range(4):
    add_box(bm, -0.75 + i*0.50, 0.0, 0.91, 0.492, 0.54, 0.10, mat_idx=3)
finish_and_export("SM_Mauer_Bruchstein_Park", bm, mats)

# ----------------------------------------------------------------------
# 3. SM_Mauer_Vorgarten (2.0m x 0.36m, +0.88m high, -1.2m foundation)
# ----------------------------------------------------------------------
clear_scene()
bm = bmesh.new()
mats = [
    get_mat("M_Mauer_Klinker", (0.28, 0.14, 0.11), 0.84),
    get_mat("M_Mauer_Putz_Alt", (0.42, 0.40, 0.36), 0.90),
    get_mat("M_Mauer_Abdeckplatte", (0.34, 0.31, 0.28), 0.82),
]
# Klinker base + deep foundation
add_box(bm, 0.0, 0.0, -0.475, 2.02, 0.38, 1.45, mat_idx=0)
# Plaster wall body
add_box(bm, 0.0, 0.0, 0.525, 2.02, 0.34, 0.55, mat_idx=1)
# Coping stone
add_box(bm, 0.0, 0.0, 0.84, 2.02, 0.42, 0.08, mat_idx=2)
# End pillar (Pfeiler)
add_box(bm, -0.95, 0.0, -0.15, 0.42, 0.44, 2.10, mat_idx=0)
add_box(bm, -0.95, 0.0, 0.94, 0.48, 0.50, 0.09, mat_idx=2)
finish_and_export("SM_Mauer_Vorgarten", bm, mats)

# ----------------------------------------------------------------------
# 4. SM_Zaun_Schmiedeeisen (2.0m, +1.28m high, -1.0m plinth foundation)
# ----------------------------------------------------------------------
clear_scene()
bm = bmesh.new()
mats = [
    get_mat("M_Mauer_Abdeckplatte", (0.34, 0.31, 0.28), 0.82),
    get_mat("M_Metall_Schmiedeeisen", (0.07, 0.08, 0.09), 0.42, 0.85),
]
# Low stone curb plinth with deep slope foundation
add_box(bm, 0.0, 0.0, -0.39, 2.02, 0.20, 1.22, mat_idx=0)
add_box(bm, 0.0, 0.0, 0.24, 2.02, 0.24, 0.05, mat_idx=0)
# End post + finial
add_box(bm, -0.98, 0.0, 0.78, 0.07, 0.07, 1.06, mat_idx=1)
add_box(bm, -0.98, 0.0, 1.34, 0.095, 0.095, 0.06, mat_idx=1)
# Horizontal rails
add_box(bm, 0.0, 0.0, 0.38, 2.00, 0.032, 0.035, mat_idx=1)
add_box(bm, 0.0, 0.0, 1.08, 2.00, 0.032, 0.035, mat_idx=1)
add_box(bm, 0.0, 0.0, 1.20, 2.00, 0.026, 0.025, mat_idx=1)
# 12 wrought-iron pickets with spear tips
for i in range(12):
    px = -0.86 + i * (1.72 / 11.0)
    add_box(bm, px, 0.0, 0.75, 0.022, 0.022, 0.98, mat_idx=1)
    # Spear tip (tapered)
    add_tapered_box(bm, px, 0.0, 1.22, 1.31, 0.038, 0.024, 0.004, 0.004, mat_idx=1)
finish_and_export("SM_Zaun_Schmiedeeisen", bm, mats)

# ----------------------------------------------------------------------
# 5. SM_Gelaender_Schlossteich (2.0m, +1.05m high, -0.9m post foundation)
# ----------------------------------------------------------------------
clear_scene()
bm = bmesh.new()
mats = [
    get_mat("M_Metall_Anthrazit", (0.09, 0.10, 0.11), 0.38, 0.85),
]
# Sturdy end post + mid post with deep foundation
for px in (-0.98, 0.02):
    add_cyl(bm, px, 0.0, -0.90, 1.04, 0.028, 0.028, segs=10, mat_idx=0)
    add_cyl(bm, px, 0.0, 0.00, 0.04, 0.06, 0.05, segs=10, mat_idx=0)
# Top rounded handrail & lower rail
add_box(bm, 0.0, 0.0, 1.03, 2.02, 0.055, 0.038, mat_idx=0)
add_box(bm, 0.0, 0.0, 0.56, 2.00, 0.032, 0.028, mat_idx=0)
add_box(bm, 0.0, 0.0, 0.14, 2.00, 0.028, 0.024, mat_idx=0)
# Vertical infill bars
for i in range(10):
    px = -0.84 + i * (1.74 / 9.0)
    if abs(px - 0.02) < 0.07:
        continue
    add_box(bm, px, 0.0, 0.58, 0.016, 0.016, 0.88, mat_idx=0)
finish_and_export("SM_Gelaender_Schlossteich", bm, mats)

# ----------------------------------------------------------------------
# 6. SM_Zaun_Garten (2.0m, +1.15m high, -0.8m post foundation)
# ----------------------------------------------------------------------
clear_scene()
bm = bmesh.new()
mats = [
    get_mat("M_Holz_Zaun_Dunkel", (0.16, 0.12, 0.09), 0.86),
    get_mat("M_Holz_Zaun_Hell", (0.24, 0.18, 0.13), 0.84),
]
# Wooden post with deep foundation
add_box(bm, -0.96, 0.0, 0.18, 0.085, 0.085, 1.96, mat_idx=0)
# Two horizontal rails
add_box(bm, 0.0, -0.025, 0.34, 2.00, 0.04, 0.065, mat_idx=0)
add_box(bm, 0.0, -0.025, 0.90, 2.00, 0.04, 0.065, mat_idx=0)
# 11 vertical wooden slats
for i in range(11):
    px = -0.84 + i * (1.74 / 10.0)
    add_box(bm, px, 0.02, 0.59, 0.115, 0.022, 1.06, mat_idx=1)
    add_tapered_box(bm, px, 0.02, 1.12, 1.17, 0.115, 0.022, 0.03, 0.022, mat_idx=1)
finish_and_export("SM_Zaun_Garten", bm, mats)

# ----------------------------------------------------------------------
# 7. SM_Verteilerkasten_Chemnitz (0.92m x 0.42m x 1.32m, -0.4m sockel)
# ----------------------------------------------------------------------
clear_scene()
bm = bmesh.new()
mats = [
    get_mat("M_Beton_Sockel", (0.24, 0.24, 0.23), 0.90),
    get_mat("M_Verteiler_Gehaeuse", (0.56, 0.57, 0.55), 0.65),
    get_mat("M_Metall_Anthrazit", (0.09, 0.10, 0.11), 0.40, 0.80),
]
# Concrete sockel
add_box(bm, 0.0, 0.0, -0.04, 0.88, 0.38, 0.72, mat_idx=0)
# Main cabinet body
add_box(bm, 0.0, 0.0, 0.80, 0.92, 0.42, 0.96, mat_idx=1)
# Double door panels on +Y front
add_box(bm, -0.22, 0.215, 0.80, 0.41, 0.02, 0.86, mat_idx=1)
add_box(bm,  0.22, 0.215, 0.80, 0.41, 0.02, 0.86, mat_idx=1)
# Door handle & lock
add_box(bm, 0.04, 0.235, 0.82, 0.04, 0.03, 0.14, mat_idx=2)
# Ventilation louver strips
for k in range(4):
    add_box(bm, -0.22, 0.228, 0.48 + k*0.045, 0.28, 0.012, 0.018, mat_idx=2)
    add_box(bm,  0.22, 0.228, 0.48 + k*0.045, 0.28, 0.012, 0.018, mat_idx=2)
# Protective sloped roof cap
add_tapered_box(bm, 0.0, 0.0, 1.28, 1.35, 0.96, 0.46, 0.92, 0.40, mat_idx=1)
finish_and_export("SM_Verteilerkasten_Chemnitz", bm, mats)

# ----------------------------------------------------------------------
# 8. SM_Infotafel_Schlossteich (1.55m x 0.24m x 2.15m, -0.5m posts)
# ----------------------------------------------------------------------
clear_scene()
bm = bmesh.new()
mats = [
    get_mat("M_Metall_Anthrazit", (0.09, 0.10, 0.11), 0.38, 0.85),
    get_mat("M_Infotafel_Grafik", (0.76, 0.74, 0.68), 0.45),
    get_mat("M_Poller_Rot", (0.58, 0.10, 0.09), 0.45),
]
# Two steel support posts
for px in (-0.72, 0.72):
    add_cyl(bm, px, 0.0, -0.50, 2.02, 0.042, 0.042, segs=12, mat_idx=0)
# Display case frame
add_box(bm, 0.0, 0.0, 1.46, 1.40, 0.12, 0.98, mat_idx=0)
# Recessed map/info panel on both sides
add_box(bm, 0.0, 0.0, 1.46, 1.28, 0.135, 0.84, mat_idx=1)
# Header accent bar ("Schlossteichpark / Schlossberg")
add_box(bm, 0.0, 0.0, 1.84, 1.28, 0.14, 0.10, mat_idx=2)
# Overhanging rain canopy roof
add_tapered_box(bm, 0.0, 0.0, 2.00, 2.14, 1.66, 0.42, 1.56, 0.22, mat_idx=0)
finish_and_export("SM_Infotafel_Schlossteich", bm, mats)

# ----------------------------------------------------------------------
# 9. SM_Poller_Chemnitz (0.16m dia x 0.92m, -0.4m foundation)
# ----------------------------------------------------------------------
clear_scene()
bm = bmesh.new()
mats = [
    get_mat("M_Metall_Anthrazit", (0.09, 0.10, 0.11), 0.35, 0.85),
    get_mat("M_Poller_Rot", (0.68, 0.08, 0.07), 0.30),
    get_mat("M_Poller_Weiss", (0.85, 0.85, 0.83), 0.30),
]
add_cyl(bm, 0.0, 0.0, -0.40, 0.56, 0.075, 0.075, segs=14, mat_idx=0)
add_cyl(bm, 0.0, 0.0, 0.56, 0.65, 0.077, 0.077, segs=14, mat_idx=1)
add_cyl(bm, 0.0, 0.0, 0.65, 0.72, 0.077, 0.077, segs=14, mat_idx=2)
add_cyl(bm, 0.0, 0.0, 0.72, 0.81, 0.077, 0.077, segs=14, mat_idx=1)
add_cyl(bm, 0.0, 0.0, 0.81, 0.89, 0.075, 0.075, segs=14, mat_idx=0)
add_cyl(bm, 0.0, 0.0, 0.89, 0.93, 0.075, 0.035, segs=14, mat_idx=0)
finish_and_export("SM_Poller_Chemnitz", bm, mats)

print("ALL 9 ASSETS GENERATED SUCCESSFULLY!")

