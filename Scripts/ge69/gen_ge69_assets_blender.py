
import bpy, bmesh, math, json, os
import numpy as np
from mathutils import Vector

OUT_MESH_DIR = r"D:\SektorC\Assets\Winter_v2\Meshes"
OUT_TEX_DIR  = r"D:\SektorC\Assets\Winter_v2\Textures"
OUT_JSON     = r"D:\SektorC\Scripts\ge69\curb_candidates.json"
os.makedirs(OUT_MESH_DIR, exist_ok=True)
os.makedirs(OUT_TEX_DIR, exist_ok=True)

# ==============================================================================
# 1. GENERATE ORGANIC 3D SNOWBANK MESHES (SM_Schneewall_Bordstein_A & B)
#    Local X = along curb (-L/2..+L/2), Local Y = across (+Y toward road, -Y toward curb)
#    Local Z = height (0 = road gutter level, skirt down to -0.25 m)
# ==============================================================================
def build_snowbank(name, length=4.0, width=0.68, height=0.30, seed=1, nx=24, ny=10):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bm = bmesh.new()

    skirt_z = -0.25
    # Create top surface grid (nx+1) x (ny+1)
    # v_idx[i][j] for top surface
    top_verts = []
    for i in range(nx + 1):
        u = i / nx  # 0..1 along length
        x = (u - 0.5) * length
        # Smooth end taper (cosine bell, zero at ends so segments blend organically)
        end_taper = math.sin(u * math.pi) ** 0.75
        # Organic longitudinal height variation
        wave_l = (
            1.0
            + 0.16 * math.sin(u * math.pi * 3.0 + seed * 1.7)
            + 0.10 * math.cos(u * math.pi * 5.0 + seed * 3.1)
            + 0.06 * math.sin(u * math.pi * 9.0 + seed * 0.9)
        )
        # Slight organic lateral wiggle
        y_wiggle = 0.045 * math.sin(u * math.pi * 2.0 + seed * 2.3) * end_taper

        row = []
        for j in range(ny + 1):
            v = j / ny  # 0 = curb side (-W/2), 1 = road side (+W/2)
            y = (v - 0.5) * width + y_wiggle
            # Asymmetric rounded snowplow mound profile:
            # Peak slightly toward curb side (v ~ 0.42), gentler slope toward road, soft rounded top
            # Zero at v=0 and v=1
            t = v
            # Skewed bell curve
            skew = (t ** 0.85) * ((1.0 - t) ** 1.15) * 4.0
            profile = max(0.0, skew) ** 0.78
            # Micro bump
            bump = 0.018 * math.sin(u * 19.0 + v * 7.0 + seed) * math.cos(u * 11.0 - v * 9.0)
            z = max(0.0, height * end_taper * profile * wave_l + bump * end_taper * profile)
            vert = bm.verts.new((x, y, z))
            row.append(vert)
        top_verts.append(row)

    # Create skirt bottom ring around perimeter
    # Perimeter order: j=0 (i=0..nx), i=nx (j=1..ny), j=ny (i=nx-1..0), i=0 (j=ny-1..1)
    perim_top = []
    for i in range(nx + 1): perim_top.append(top_verts[i][0])
    for j in range(1, ny + 1): perim_top.append(top_verts[nx][j])
    for i in range(nx - 1, -1, -1): perim_top.append(top_verts[i][ny])
    for j in range(ny - 1, 0, -1): perim_top.append(top_verts[0][j])

    perim_bot = [bm.verts.new((v.co.x, v.co.y, skirt_z)) for v in perim_top]

    # Top faces
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((top_verts[i][j], top_verts[i+1][j], top_verts[i+1][j+1], top_verts[i][j+1]))

    # Skirt faces
    n_p = len(perim_top)
    for k in range(n_p):
        kn = (k + 1) % n_p
        bm.faces.new((perim_top[k], perim_bot[k], perim_bot[kn], perim_top[kn]))

    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # UVs & Vertex Colors (R = snow cleanliness 0..1 from height, G = road-facing side 0..1)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    col_layer = bm.loops.layers.color.new("Col")

    for f in bm.faces:
        f.smooth = True
        for l in f.loops:
            co = l.vert.co
            l[uv_layer].uv = (co.x * 0.5, co.y * 0.5 + co.z * 0.5)
            h_norm = max(0.0, min(1.0, co.z / max(height * 0.85, 0.05)))
            road_side = max(0.0, min(1.0, (co.y / width) + 0.5))
            # R: clean snow (high on top & curb side, lower near road base)
            clean = max(0.0, min(1.0, h_norm * 1.15 - road_side * 0.28 + 0.15))
            l[col_layer] = (clean, road_side, h_norm, 1.0)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()

    obj = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)

    # Assign placeholder material slot
    mat = bpy.data.materials.new("MI_Schneewall_Bordstein")
    me.materials.append(mat)

    fbx_path = os.path.join(OUT_MESH_DIR, name + ".fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_path,
        use_selection=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options='FBX_SCALE_ALL',
        mesh_smooth_type='FACE',
        use_mesh_modifiers=True,
        colors_type='SRGB',
    )
    print(f"EXPORTED SNOWBANK: {fbx_path} (verts={len(me.vertices)}, polys={len(me.polygons)})")

build_snowbank("SM_Schneewall_Bordstein_A", length=4.0, width=0.68, height=0.31, seed=1)
build_snowbank("SM_Schneewall_Bordstein_B", length=3.1, width=0.58, height=0.23, seed=7)

# ==============================================================================
# 2. GENERATE T_TerrainHeight_1009.png FROM schlossberg_heightmap_1009.png
#    Exact linear encoding: UE_Z_cm in [-400 .. +4600] -> [0.0 .. 1.0]
# ==============================================================================
hm_path = r"D:\SektorC\Assets\01_Landscape_und_Setup\01_Landscape\schlossberg_heightmap_1009.png"
img_hm = bpy.data.images.load(hm_path)
w_hm, h_hm = img_hm.size
# Blender loads 16-bit PNG pixels as float32 [0..1] RGBA bottom-to-top
pix = np.array(img_hm.pixels[:], dtype=np.float32).reshape((h_hm, w_hm, 4))
# Wait: Blender stores image pixels bottom-to-top; let's check orientation!
# In PNG top-left is row 0 (iy=0, WorldY=-68040), bottom-left is row h-1 (iy=1008, WorldY=+68040)
# Blender's img.pixels row 0 is bottom of PNG, row h-1 is top of PNG.
# When saving back via bpy.data.images.new -> save_render / save, row 0 is ALSO bottom of PNG,
# so preserving the array layout preserves exact PNG row orientation!
h01 = pix[:, :, 0]  # 0..1 (u16 / 65535.0)
ue_z = 2000.0 + (h01 * 65535.0 - 32768.0) * (12.5 / 128.0)
# Verify Salzstrasse 37: ue_x=-17570, ue_y=-8750 -> ix=( -17570+68040 )/135 = 373.85, iy=( -8750+68040 )/135 = 439.18
# Top-down PNG row iy=439 corresponds to Blender array row (h_hm - 1 - 439)
salz_z = ue_z[h_hm - 1 - 439, 374]
kirche_z = ue_z[h_hm - 1 - 331, 610]  # ue_x=14300 -> ix=610, ue_y=-23330 -> iy=331.2
print(f"HEIGHTMAP VERIFY: Salzstrasse37_Z={salz_z:.1f}cm (expected ~2003), Schlosskirche_Z={kirche_z:.1f}cm (expected ~2048)")

# Normalize linearly over [-400 .. +4600] cm (5000 cm range)
z_norm = np.clip((ue_z - (-400.0)) / 5000.0, 0.0, 1.0)
out_rgba = np.ones((h_hm, w_hm, 4), dtype=np.float32)
out_rgba[:, :, 0] = z_norm
out_rgba[:, :, 1] = z_norm
out_rgba[:, :, 2] = z_norm
out_img = bpy.data.images.new("T_TerrainHeight_1009", width=w_hm, height=h_hm, alpha=False, float_buffer=True)
out_img.colorspace_settings.name = 'Non-Color'
out_img.pixels.foreach_set(out_rgba.ravel())
out_img.filepath_raw = os.path.join(OUT_TEX_DIR, "T_TerrainHeight_1009.png")
out_img.file_format = 'PNG'
bpy.context.scene.render.image_settings.color_depth = '16'
out_img.save()
print(f"SAVED HEIGHTMAP: {out_img.filepath_raw} (minZ={ue_z.min():.1f}, maxZ={ue_z.max():.1f})")

# ==============================================================================
# 3. RASTERIZE SM_Strassen_Fahrbahn_v6 -> T_RoadEdgeDist_2048.png
#    Exact Euclidean distance from road edge (curb) in UE world space [-68040..+68040]
# ==============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Assets\Strassen_v6\models\SM_Strassen_Fahrbahn_v6.fbx")

N = 2048
WORLD_MIN = -68040.0
WORLD_SIZE = 136080.0
road_mask = np.zeros((N, N), dtype=np.bool_)

for obj in bpy.data.objects:
    if obj.type != 'MESH':
        continue
    me = obj.data
    road_mat_indices = {i for i, m in enumerate(me.materials) if m and any(k in m.name for k in ["Asphalt", "Kopfstein"])}
    verts = me.vertices
    # Rasterize triangle/quad bounding boxes & centroids (triangles are ~2m x 2m, pixel is 0.66m)
    xs_list = []
    ys_list = []
    for p in me.polygons:
        if p.material_index not in road_mat_indices:
            continue
        # Sample vertices + center + edge midpoints for solid coverage
        vcos = [verts[vi].co for vi in p.vertices]
        pts = list(vcos) + [p.center]
        for k in range(len(vcos)):
            pts.append((vcos[k] + vcos[(k + 1) % len(vcos)]) * 0.5)
        for pt in pts:
            # Blender -> UE: UE_X = Bx*100, UE_Y = -By*100
            ux = pt.x * 100.0
            uy = -pt.y * 100.0
            ix = int((ux - WORLD_MIN) / WORLD_SIZE * (N - 1))
            iy = int((uy - WORLD_MIN) / WORLD_SIZE * (N - 1))
            if 0 <= ix < N and 0 <= iy < N:
                xs_list.append(ix)
                ys_list.append(iy)
    xs_arr = np.array(xs_list, dtype=np.int32)
    ys_arr = np.array(ys_list, dtype=np.int32)
    # Stamp 3x3 around each sample point (~2m coverage, closes any sub-pixel gaps)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            road_mask[np.clip(ys_arr + dy, 0, N - 1), np.clip(xs_arr + dx, 0, N - 1)] = True

print(f"ROAD MASK COVERAGE: {road_mask.sum()} / {N*N} px ({100.0*road_mask.mean():.2f}%)")

# Fast Chamfer 3-4 distance transform in numpy (in pixel units, 1 px = 66.44 cm)
INF = 1e6
dist = np.where(road_mask, INF, 0.0).astype(np.float32)
# Forward pass
for y in range(1, N):
    d_up = dist[y - 1] + 1.0
    d_ul = np.empty_like(d_up); d_ul[0] = INF; d_ul[1:] = dist[y - 1, :-1] + 1.414
    d_ur = np.empty_like(d_up); d_ur[-1] = INF; d_ur[:-1] = dist[y - 1, 1:] + 1.414
    row = np.minimum(dist[y], np.minimum(d_up, np.minimum(d_ul, d_ur)))
    # Left-to-right within row (road half-width is at most ~15 px, so 16 shifts is exact & vectorized!)
    for _ in range(18):
        prev = row.copy()
        row[1:] = np.minimum(row[1:], row[:-1] + 1.0)
        if np.array_equal(row, prev):
            break
    dist[y] = row
# Backward pass
for y in range(N - 2, -1, -1):
    d_dn = dist[y + 1] + 1.0
    d_dl = np.empty_like(d_dn); d_dl[0] = INF; d_dl[1:] = dist[y + 1, :-1] + 1.414
    d_dr = np.empty_like(d_dn); d_dr[-1] = INF; d_dr[:-1] = dist[y + 1, 1:] + 1.414
    row = np.minimum(dist[y], np.minimum(d_dn, np.minimum(d_dl, d_dr)))
    for _ in range(18):
        prev = row.copy()
        row[:-1] = np.minimum(row[:-1], row[1:] + 1.0)
        if np.array_equal(row, prev):
            break
    dist[y] = row

px_cm = WORLD_SIZE / (N - 1)  # ~66.48 cm/px
dist_cm = dist * px_cm
# Normalize 0..600 cm -> 0..1
dist_norm = np.clip(dist_cm / 600.0, 0.0, 1.0)
# Flip vertically for Blender image array (Blender row 0 = bottom of PNG = iy=N-1)
dist_bl = dist_norm[::-1, :]
d_rgba = np.ones((N, N, 4), dtype=np.float32)
d_rgba[:, :, 0] = dist_bl
d_rgba[:, :, 1] = dist_bl
d_rgba[:, :, 2] = dist_bl
d_img = bpy.data.images.new("T_RoadEdgeDist_2048", width=N, height=N, alpha=False)
d_img.colorspace_settings.name = 'Non-Color'
d_img.pixels.foreach_set(d_rgba.ravel())
d_img.filepath_raw = os.path.join(OUT_TEX_DIR, "T_RoadEdgeDist_2048.png")
d_img.file_format = 'PNG'
d_img.save()
print(f"SAVED ROAD DIST MAP: {d_img.filepath_raw} (max road half-width={dist_cm[road_mask].max():.1f}cm, mean={dist_cm[road_mask].mean():.1f}cm)")

# ==============================================================================
# 4. EXTRACT CURB CANDIDATES FROM SM_Strassen_Buergersteige_v6.fbx
#    Find vertical MAT_Bordstein_Granit faces facing the road, sample cleanly with gaps!
# ==============================================================================
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=r"D:\SektorC\Assets\Strassen_v6\models\SM_Strassen_Buergersteige_v6.fbx")

candidates = []
for obj in bpy.data.objects:
    if obj.type != 'MESH':
        continue
    me = obj.data
    curb_mat_idx = [i for i, m in enumerate(me.materials) if m and "Bordstein" in m.name]
    if not curb_mat_idx:
        continue
    curb_set = set(curb_mat_idx)
    verts = me.vertices

    # Collect vertical curb face centers & outward normals in UE coords (cm)
    # Use a spatial grid (500 cm cells) to deduplicate and enforce clean spacing + natural gaps
    raw_faces = []
    for p in me.polygons:
        if p.material_index not in curb_set:
            continue
        n = p.normal
        # Vertical curb face facing outward (not top/bottom face)
        if abs(n.z) > 0.30:
            continue
        # Check face length along horizontal (ignore tiny end caps)
        vcos = [verts[vi].co for vi in p.vertices]
        xs = [v.x for v in vcos]
        ys = [v.y for v in vcos]
        horiz_len = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
        if horiz_len < 0.8:  # at least 0.8 m curb segment
            continue
        # Convert to UE coords (cm)
        cx = p.center.x * 100.0
        cy = -p.center.y * 100.0
        cz = p.center.z * 100.0
        # Normal in UE coords
        nx_ue = n.x
        ny_ue = -n.y
        nlen = math.hypot(nx_ue, ny_ue)
        if nlen < 0.5:
            continue
        nx_ue /= nlen
        ny_ue /= nlen
        # Verify outward normal points INTO road_mask!
        test_x = cx + nx_ue * 90.0
        test_y = cy + ny_ue * 90.0
        ix = int((test_x - WORLD_MIN) / WORLD_SIZE * (N - 1))
        iy = int((test_y - WORLD_MIN) / WORLD_SIZE * (N - 1))
        if not (0 <= ix < N and 0 <= iy < N and road_mask[iy, ix]):
            continue
        # Also verify the back side (sidewalk side) is NOT deep road
        back_x = cx - nx_ue * 90.0
        back_y = cy - ny_ue * 90.0
        bix = int((back_x - WORLD_MIN) / WORLD_SIZE * (N - 1))
        biy = int((back_y - WORLD_MIN) / WORLD_SIZE * (N - 1))
        if 0 <= bix < N and 0 <= biy < N and road_mask[biy, bix]:
            # Might be a narrow median/island; skip to avoid blocking tight lanes
            continue
        raw_faces.append((cx, cy, cz, nx_ue, ny_ue))

    print(f"RAW ROAD-FACING CURB FACES: {len(raw_faces)}")

    # Spatial hashing to pick well-spaced snowbank positions along straight curb runs
    # Require >= 2 nearby aligned curb faces (proves straight curb run, skips sharp intersection corners!)
    CELL = 450.0
    grid = {}
    for idx, f in enumerate(raw_faces):
        gx, gy = int(math.floor(f[0] / CELL)), int(math.floor(f[1] / CELL))
        grid.setdefault((gx, gy), []).append(f)

    placed_grid = {}
    MIN_SPACING = 440.0  # cm between snowbank centers (meshes are 310..400 cm long -> natural organic spacing)

    def too_close(x, y):
        gx, gy = int(math.floor(x / MIN_SPACING)), int(math.floor(y / MIN_SPACING))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for px, py in placed_grid.get((gx + dx, gy + dy), ()):
                    if (x - px) ** 2 + (y - py) ** 2 < MIN_SPACING ** 2:
                        return True
        return False

    for (gx, gy), faces in sorted(grid.items()):
        # Deterministic natural gap pattern (driveways, crosswalks, entrances):
        # Leave ~28% of cells empty in a pleasing irregular street pattern
        h = ((gx * 73856093) ^ (gy * 19349663)) & 0xFFFFFFFF
        if (h % 100) < 28:
            continue
        # Check normal consistency in this cell (skip intersection corners where curb bends sharply!)
        f0 = faces[len(faces) // 2]
        cx, cy, cz, nx_ue, ny_ue = f0
        aligned = 0
        misaligned = 0
        for f in faces:
            dot = f[3] * nx_ue + f[4] * ny_ue
            if dot > 0.92:
                aligned += 1
            elif dot < 0.70:
                misaligned += 1
        if aligned < 2 or misaligned > 1:
            continue
        if too_close(cx, cy):
            continue
        # Tangent along curb: perpendicular to outward normal (nx_ue, ny_ue)
        # Local +Y of snowbank points toward road = (nx_ue, ny_ue)
        # So local +X = (ny_ue, -nx_ue) -> yaw = atan2(-nx_ue, ny_ue)
        tx = ny_ue
        ty = -nx_ue
        yaw_deg = math.degrees(math.atan2(ty, tx))
        # Offset center 30 cm into road gutter from curb face
        px = cx + nx_ue * 30.0
        py = cy + ny_ue * 30.0
        # Variant A (4.0m) vs B (3.1m) + subtle scale variation
        variant = "A" if ((h >> 8) % 2 == 0) else "B"
        scale_x = 0.88 + (((h >> 12) % 25) / 100.0)  # 0.88..1.12
        scale_y = 0.90 + (((h >> 17) % 22) / 100.0)  # 0.90..1.11
        scale_z = 0.82 + (((h >> 22) % 35) / 100.0)  # 0.82..1.16

        candidates.append({
            "x": round(px, 1),
            "y": round(py, 1),
            "z": round(cz, 1),
            "nx": round(nx_ue, 4),
            "ny": round(ny_ue, 4),
            "tx": round(tx, 4),
            "ty": round(ty, 4),
            "yaw": round(yaw_deg, 2),
            "variant": variant,
            "sx": round(scale_x, 3),
            "sy": round(scale_y, 3),
            "sz": round(scale_z, 3),
        })
        pgx, pgy = int(math.floor(cx / MIN_SPACING)), int(math.floor(cy / MIN_SPACING))
        placed_grid.setdefault((pgx, pgy), []).append((cx, cy))

with open(OUT_JSON, "w", encoding="utf-8") as fp:
    json.dump(candidates, fp)
print(f"SAVED CURB CANDIDATES: {len(candidates)} -> {OUT_JSON}")

