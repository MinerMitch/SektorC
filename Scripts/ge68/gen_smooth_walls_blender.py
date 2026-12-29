
import bpy, bmesh, math, os, json, random

CHAINS_JSON = r"D:\SektorC\Scripts\ge68\wall_chains.json"
OUT_DIR = r"D:\SektorC\Assets\Mauern_Glatt"
os.makedirs(OUT_DIR, exist_ok=True)

data = json.load(open(CHAINS_JSON, encoding="utf-8"))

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

def ue_to_bl(x_cm, y_cm, z_cm, orig_cm):
    # Blender FBX export with axis_forward='-Y', axis_up='Z' maps:
    # X_ue = X_bl*100, Y_ue = -Y_bl*100, Z_ue = Z_bl*100
    return (
        (x_cm - orig_cm[0]) / 100.0,
        -(y_cm - orig_cm[1]) / 100.0,
        (z_cm - orig_cm[2]) / 100.0,
    )

def compute_miter_normals(pts_bl):
    """Compute horizontal 2D miter normal (nx, ny) at each point in Blender XY."""
    n = len(pts_bl)
    seg_n = []
    for i in range(n - 1):
        dx = pts_bl[i+1][0] - pts_bl[i][0]
        dy = pts_bl[i+1][1] - pts_bl[i][1]
        l = math.hypot(dx, dy)
        if l < 1e-6:
            seg_n.append((0.0, 1.0))
        else:
            seg_n.append((-dy / l, dx / l))
    normals = []
    for i in range(n):
        if i == 0:
            normals.append(seg_n[0])
        elif i == n - 1:
            normals.append(seg_n[-1])
        else:
            n0 = seg_n[i-1]
            n1 = seg_n[i]
            mx = n0[0] + n1[0]
            my = n0[1] + n1[1]
            ml = math.hypot(mx, my)
            if ml < 1e-4:
                normals.append(n1)
            else:
                mx /= ml
                my /= ml
                dot = max(0.45, mx * n1[0] + my * n1[1])
                scale = min(1.5, 1.0 / dot)
                normals.append((mx * scale, my * scale))
    return normals

def add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, profile, mat_idx):
    """
    Extrude a closed 2D cross-section profile along the 3D polyline.
    Each profile item is (offset_y, z_offset_or_None_for_bottom).
    All vertical edges stay 100% strictly vertical (plumb)!
    profile must be ordered CCW around the cross-section.
    """
    n = len(pts_bl)
    m = len(profile)
    rings = []
    for i in range(n):
        px, py, pz = pts_bl[i]
        nx, ny = normals[i]
        bot_dz = dz_bots_m[i]
        ring = []
        for (oy, oz) in profile:
            z_val = pz + (bot_dz if oz is None else oz)
            v = bm.verts.new((px + nx * oy, py + ny * oy, z_val))
            ring.append(v)
        rings.append(ring)
    
    # Side quads
    for i in range(n - 1):
        r0 = rings[i]
        r1 = rings[i+1]
        for j in range(m):
            jn = (j + 1) % m
            try:
                f = bm.faces.new((r0[j], r1[j], r1[jn], r0[jn]))
                f.material_index = mat_idx
            except ValueError:
                pass
    # Start & end caps
    try:
        f0 = bm.faces.new(list(reversed(rings[0])))
        f0.material_index = mat_idx
    except ValueError:
        pass
    try:
        f1 = bm.faces.new(rings[-1])
        f1.material_index = mat_idx
    except ValueError:
        pass

def add_sheared_stone_block(bm, p0, p1, nx, ny, half_y, depth, z0_rel, z1_rel, side, mat_idx):
    """
    Add a 3D protruding stone block between p0 and p1 along the slope.
    Vertical edges are 100% plumb; top/bottom faces follow the slope smoothly!
    """
    y_in = side * (half_y - 0.015)
    y_out = side * (half_y + depth * 0.72)
    # 8 vertices: (end 0/1) x (in/out) x (bot/top)
    v = []
    for p in (p0, p1):
        for oy in (y_in, y_out):
            for oz in (z0_rel, z1_rel):
                v.append(bm.verts.new((p[0] + nx * oy, p[1] + ny * oy, p[2] + oz)))
    # 0:0,in,b  1:0,in,t  2:0,out,b  3:0,out,t
    # 4:1,in,b  5:1,in,t  6:1,out,b  7:1,out,t
    for fi in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
        try:
            f = bm.faces.new([v[k] for k in fi])
            f.material_index = mat_idx
        except ValueError:
            pass

def add_plumb_pillar(bm, cx, cy, cz, tx, ty, sx, sy, z_bot, z_top, sx_top=None, sy_top=None, mat_idx=0):
    """Add a 100% vertical (plumb) rectangular or tapered pillar aligned to horizontal tangent (tx, ty)."""
    if sx_top is None: sx_top = sx
    if sy_top is None: sy_top = sy
    nx, ny = -ty, tx
    hx0, hy0 = sx * 0.5, sy * 0.5
    hx1, hy1 = sx_top * 0.5, sy_top * 0.5
    
    def pt(ox, oy, oz):
        return bm.verts.new((cx + tx * ox + nx * oy, cy + ty * ox + ny * oy, cz + oz))
    
    v = [
        pt(-hx0, -hy0, z_bot), pt(-hx1, -hy1, z_top),
        pt(-hx0,  hy0, z_bot), pt(-hx1,  hy1, z_top),
        pt( hx0, -hy0, z_bot), pt( hx1, -hy1, z_top),
        pt( hx0,  hy0, z_bot), pt( hx1,  hy1, z_top),
    ]
    for fi in [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]:
        try:
            f = bm.faces.new([v[k] for k in fi])
            f.material_index = mat_idx
        except ValueError:
            pass

def box_project_uv(bm, scale=0.5):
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

def export_wall_group(name, chains, mat_specs, builder_fn, seed):
    clear_scene()
    rng = random.Random(seed)
    bm = bmesh.new()
    
    # Compute centroid in UE cm so local mesh coords stay compact and precise
    all_pts = [p for c in chains for p in c["pts"]]
    orig_cm = (
        round(sum(p["x"] for p in all_pts) / len(all_pts), 2),
        round(sum(p["y"] for p in all_pts) / len(all_pts), 2),
        round(sum(p["z"] for p in all_pts) / len(all_pts), 2),
    )
    
    for chain in chains:
        pts_raw = chain["pts"]
        if len(pts_raw) < 2:
            continue
        pts_bl = [ue_to_bl(p["x"], p["y"], p["z"], orig_cm) for p in pts_raw]
        dz_bots_m = [p["dz_bot"] / 100.0 for p in pts_raw]
        corners = [p["corner"] for p in pts_raw]
        normals = compute_miter_normals(pts_bl)
        builder_fn(bm, pts_bl, dz_bots_m, normals, corners, rng)
    
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_project_uv(bm, scale=0.5)
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    for mn, mc, mr in mat_specs:
        obj.data.materials.append(get_mat(mn, mc, mr))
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
    print(f"EXPORTED {name}: chains={len(chains)} verts={len(mesh.vertices)} polys={len(mesh.polygons)} orig_cm={orig_cm}")
    return {"name": name, "fbx": out_fbx, "orig_cm": list(orig_cm), "verts": len(mesh.vertices), "polys": len(mesh.polygons)}

# ------------------------------------------------------------------
# Builder 1: Stuetzmauer (Chemnitzer Porphyr retaining wall, +2.91m, deep foundation)
# ------------------------------------------------------------------
def build_stuetzmauer(bm, pts_bl, dz_bots_m, normals, corners, rng):
    # 1. Continuous tapered mortar core (mat 0)
    core_profile = [
        (-0.36, None), (0.36, None),
        (0.27, 2.74), (-0.27, 2.74),
    ]
    add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, core_profile, mat_idx=0)
    
    # 2. Continuous coping stone / Abdeckplatte (mat 3)
    coping_profile = [
        (-0.33, 2.74), (0.33, 2.74),
        (0.33, 2.91), (-0.33, 2.91),
    ]
    add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, coping_profile, mat_idx=3)
    
    # 3. Course-laid 3D protruding Porphyr blocks along each segment (sheared along slope!)
    for i in range(len(pts_bl) - 1):
        pA, pB = pts_bl[i], pts_bl[i+1]
        dx, dy = pB[0] - pA[0], pB[1] - pA[1]
        seg_l = math.hypot(dx, dy)
        if seg_l < 0.08:
            continue
        nx, ny = -dy / seg_l, dx / seg_l
        
        z = -0.35
        course = 0
        while z < 2.66:
            ch = rng.uniform(0.24, 0.34)
            if z + ch > 2.72:
                ch = 2.72 - z
            t_h = max(0.0, min(1.0, (z + 2.20) / 4.94))
            half_y = (0.72 * (1.0 - t_h) + 0.54 * t_h) * 0.5
            s = 0.02 if (course % 2 == 0) else 0.0
            while s < seg_l - 0.06:
                bw = rng.uniform(0.36, 0.62)
                s0 = s
                s1 = min(seg_l - 0.015, s + bw - 0.018)
                if s1 - s0 > 0.12:
                    t0, t1 = s0 / seg_l, s1 / seg_l
                    bp0 = (pA[0] + (pB[0]-pA[0])*t0, pA[1] + (pB[1]-pA[1])*t0, pA[2] + (pB[2]-pA[2])*t0)
                    bp1 = (pA[0] + (pB[0]-pA[0])*t1, pA[1] + (pB[1]-pA[1])*t1, pA[2] + (pB[2]-pA[2])*t1)
                    for side in (-1.0, 1.0):
                        depth = rng.uniform(0.04, 0.085)
                        mi = 1 if rng.random() < 0.58 else 2
                        add_sheared_stone_block(bm, bp0, bp1, nx, ny, half_y, depth, z, z + ch - 0.018, side, mi)
                s += bw
            z += ch
            course += 1
    
    # 4. Plumb vertical buttresses/pilasters at corners & every ~4.0 m (mat 2)
    dist_since = 999.0
    for i, p in enumerate(pts_bl):
        if i > 0:
            dist_since += math.hypot(p[0]-pts_bl[i-1][0], p[1]-pts_bl[i-1][1])
        if corners[i] or i == 0 or i == len(pts_bl)-1 or dist_since >= 4.0:
            dist_since = 0.0
            if i < len(pts_bl) - 1:
                tx, ty = pts_bl[i+1][0] - p[0], pts_bl[i+1][1] - p[1]
            else:
                tx, ty = p[0] - pts_bl[i-1][0], p[1] - pts_bl[i-1][1]
            tl = math.hypot(tx, ty) + 1e-6
            tx, ty = tx / tl, ty / tl
            add_plumb_pillar(bm, p[0], p[1], p[2], tx, ty, 0.24, 0.80, dz_bots_m[i], 2.75, 0.22, 0.64, mat_idx=2)

# ------------------------------------------------------------------
# Builder 2: Mauer_Park (Bruchstein park/waterfront wall, +0.96m)
# ------------------------------------------------------------------
def build_mauer_park(bm, pts_bl, dz_bots_m, normals, corners, rng):
    core_profile = [
        (-0.25, None), (0.25, None),
        (0.22, 0.86), (-0.22, 0.86),
    ]
    add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, core_profile, mat_idx=0)
    
    coping_profile = [
        (-0.27, 0.86), (0.27, 0.86),
        (0.27, 0.96), (-0.27, 0.96),
    ]
    add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, coping_profile, mat_idx=3)
    
    for i in range(len(pts_bl) - 1):
        pA, pB = pts_bl[i], pts_bl[i+1]
        dx, dy = pB[0] - pA[0], pB[1] - pA[1]
        seg_l = math.hypot(dx, dy)
        if seg_l < 0.08:
            continue
        nx, ny = -dy / seg_l, dx / seg_l
        
        z = -0.25
        course = 0
        while z < 0.82:
            ch = rng.uniform(0.18, 0.24)
            if z + ch > 0.85:
                ch = 0.85 - z
            s = 0.02 if (course % 2 == 0) else 0.0
            while s < seg_l - 0.05:
                bw = rng.uniform(0.30, 0.52)
                s0 = s
                s1 = min(seg_l - 0.014, s + bw - 0.015)
                if s1 - s0 > 0.10:
                    t0, t1 = s0 / seg_l, s1 / seg_l
                    bp0 = (pA[0] + (pB[0]-pA[0])*t0, pA[1] + (pB[1]-pA[1])*t0, pA[2] + (pB[2]-pA[2])*t0)
                    bp1 = (pA[0] + (pB[0]-pA[0])*t1, pA[1] + (pB[1]-pA[1])*t1, pA[2] + (pB[2]-pA[2])*t1)
                    for side in (-1.0, 1.0):
                        depth = rng.uniform(0.03, 0.065)
                        mi = 2 if rng.random() < 0.55 else 1
                        add_sheared_stone_block(bm, bp0, bp1, nx, ny, 0.225, depth, z, z + ch - 0.014, side, mi)
                s += bw
            z += ch
            course += 1

# ------------------------------------------------------------------
# Builder 3: Mauer_Vorgarten (Klinker base + plaster body + coping + plumb pillars)
# ------------------------------------------------------------------
def build_mauer_vorgarten(bm, pts_bl, dz_bots_m, normals, corners, rng):
    # 1. Klinker base + deep foundation (mat 0)
    klinker_profile = [
        (-0.19, None), (0.19, None),
        (0.19, 0.25), (-0.19, 0.25),
    ]
    add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, klinker_profile, mat_idx=0)
    
    # 2. Plaster wall body (mat 1)
    putz_profile = [
        (-0.17, 0.25), (0.17, 0.25),
        (0.17, 0.80), (-0.17, 0.80),
    ]
    add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, putz_profile, mat_idx=1)
    
    # 3. Coping stone (mat 2)
    coping_profile = [
        (-0.21, 0.80), (0.21, 0.80),
        (0.21, 0.88), (-0.21, 0.88),
    ]
    add_extruded_ribbon(bm, pts_bl, dz_bots_m, normals, coping_profile, mat_idx=2)
    
    # 4. Plumb vertical Klinker pillars + sandstone cap at ends, corners, and every ~3.8 m
    dist_since = 999.0
    for i, p in enumerate(pts_bl):
        if i > 0:
            dist_since += math.hypot(p[0]-pts_bl[i-1][0], p[1]-pts_bl[i-1][1])
        if corners[i] or i == 0 or i == len(pts_bl)-1 or dist_since >= 3.8:
            dist_since = 0.0
            if i < len(pts_bl) - 1:
                tx, ty = pts_bl[i+1][0] - p[0], pts_bl[i+1][1] - p[1]
            else:
                tx, ty = p[0] - pts_bl[i-1][0], p[1] - pts_bl[i-1][1]
            tl = math.hypot(tx, ty) + 1e-6
            tx, ty = tx / tl, ty / tl
            add_plumb_pillar(bm, p[0], p[1], p[2], tx, ty, 0.42, 0.44, dz_bots_m[i], 0.90, mat_idx=0)
            add_plumb_pillar(bm, p[0], p[1], p[2], tx, ty, 0.48, 0.50, 0.90, 0.99, mat_idx=2)

# Run all 3 exports
meta = {}

mats_porphyr = [
    ("M_Mauer_Moertel", (0.18, 0.17, 0.16), 0.92),
    ("M_Mauer_Porphyr_Braun", (0.28, 0.19, 0.17), 0.88),
    ("M_Mauer_Porphyr_Grau", (0.24, 0.23, 0.22), 0.88),
    ("M_Mauer_Abdeckplatte", (0.34, 0.31, 0.28), 0.82),
]
meta["Stuetzmauer"] = export_wall_group("SM_Mauern_Glatt_Stuetzmauer", data["Stuetzmauer"], mats_porphyr, build_stuetzmauer, 101)

mats_park = mats_porphyr
meta["Mauer_Park"] = export_wall_group("SM_Mauern_Glatt_Park", data["Mauer_Park"], mats_park, build_mauer_park, 202)

mats_vorgarten = [
    ("M_Mauer_Klinker", (0.28, 0.14, 0.11), 0.84),
    ("M_Mauer_Putz_Alt", (0.42, 0.40, 0.36), 0.90),
    ("M_Mauer_Abdeckplatte", (0.34, 0.31, 0.28), 0.82),
]
meta["Mauer_Vorgarten"] = export_wall_group("SM_Mauern_Glatt_Vorgarten", data["Mauer_Vorgarten"], mats_vorgarten, build_mauer_vorgarten, 303)

with open(r"D:\SektorC\Scripts\ge68\smooth_walls_meta.json", "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
print("ALL 3 SMOOTH WALL FBXs EXPORTED SUCCESSFULLY!")
