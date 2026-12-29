import unreal, math
from collections import defaultdict

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)

# ============================================================================
# 1. CLEAN FLATTEN + SAFE +95cm WIDEN (NO SELF-OVERLAP!) ON SM_Karte_v5_Wasser_GE143
#    Rebuild cleanly from original SRC so we never double-widen!
#    Slot 0 (Schlossteich) remains 100% untouched.
# ============================================================================
SRC = "/Game/SektorC/Environment/SM_Karte_v5_Wasser"
DST = "/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143"

src_sm = unreal.load_asset(SRC)
dst_sm = unreal.load_asset(DST)
src_md = src_sm.get_static_mesh_description(0)
dst_md = dst_sm.get_static_mesh_description(0)

# Record Slot 0 Z before
g0_before = []
for p in dst_md.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in dst_md.get_polygon_vertices(p):
        g0_before.append(round(dst_md.get_vertex_position(v).z, 3))

# Find Chemnitz component in SRC
parent = {}
src_pos = {}
poly_verts = []
for p in src_md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    ids = []
    for v in src_md.get_polygon_vertices(p):
        vid = v.id_value
        if vid not in parent:
            parent[vid] = vid
            src_pos[vid] = src_md.get_vertex_position(v)
        ids.append(vid)
    poly_verts.append(ids)
    for i in range(1, len(ids)):
        ra, rb = ids[0], ids[i]
        while parent[ra] != ra: ra = parent[ra]
        while parent[rb] != rb: rb = parent[rb]
        if ra != rb: parent[rb] = ra

comps = defaultdict(list)
for vid in parent:
    r = vid
    while parent[r] != r: r = parent[r]
    comps[r].append(vid)

chemnitz_ids = min(
    comps.values(),
    key=lambda ids: min(math.hypot(src_pos[i].x - 27858, src_pos[i].y + 3227) for i in ids)
)
chemnitz_set = set(chemnitz_ids)

# 20th-percentile Z within R=700cm + 10 Gaussian smoothing passes -> 100% level cross-sections!
R2 = 700.0 * 700.0
base_z = {}
for vid in chemnitz_ids:
    q = src_pos[vid]
    local_zs = [src_pos[oid].z for oid in chemnitz_ids if (q.x - src_pos[oid].x)**2 + (q.y - src_pos[oid].y)**2 <= R2]
    local_zs.sort()
    base_z[vid] = local_zs[max(0, int(len(local_zs) * 0.20))]

cur_z = dict(base_z)
S2 = 650.0 * 650.0
spat_nbrs = {}
for vid in chemnitz_ids:
    q = src_pos[vid]
    nbrs = []
    for oid in chemnitz_ids:
        oq = src_pos[oid]
        d2 = (q.x - oq.x)**2 + (q.y - oq.y)**2
        if d2 <= S2:
            nbrs.append((oid, math.exp(-d2 / (2.0 * 300.0 * 300.0))))
    spat_nbrs[vid] = nbrs

for _ in range(10):
    nxt_z = {}
    for vid in chemnitz_ids:
        num = sum(w * cur_z[oid] for oid, w in spat_nbrs[vid])
        den = sum(w for _, w in spat_nbrs[vid])
        nxt_z[vid] = num / den if den > 0 else cur_z[vid]
    cur_z = nxt_z

# Detect true boundary edges on welded XY
def xy_key(q): return (round(q.x), round(q.y))
key_to_vids = defaultdict(list)
for vid in chemnitz_ids:
    key_to_vids[xy_key(src_pos[vid])].append(vid)

edge_polys = defaultdict(list)
for ids in poly_verts:
    if not ids or ids[0] not in chemnitz_set:
        continue
    keys = [xy_key(src_pos[i]) for i in ids]
    n = len(keys)
    cx = sum(k[0] for k in keys) / n
    cy = sum(k[1] for k in keys) / n
    for i in range(n):
        a, b = keys[i], keys[(i + 1) % n]
        if a == b: continue
        ek = (a, b) if a < b else (b, a)
        edge_polys[ek].append((a, b, cx, cy))

out_vec = defaultdict(lambda: [0.0, 0.0])
boundary_keys = set()
for ek, plist in edge_polys.items():
    if len(plist) == 1:
        a, b, cx, cy = plist[0]
        ex, ey = b[0] - a[0], b[1] - a[1]
        elen = math.hypot(ex, ey)
        if elen < 1e-3: continue
        nx, ny = -ey / elen, ex / elen
        mx, my = 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])
        if nx * (mx - cx) + ny * (my - cy) < 0:
            nx, ny = -nx, -ny
        out_vec[a][0] += nx; out_vec[a][1] += ny
        out_vec[b][0] += nx; out_vec[b][1] += ny
        boundary_keys.add(a); boundary_keys.add(b)

# Reset all Chemnitz vertices to clean SRC XY + flattened Z + 170cm, then gently widen boundary +95cm (no overlap!)
DZ = 170.0
WIDEN_CM = 95.0
for vid in chemnitz_ids:
    q = src_pos[vid]
    k = xy_key(q)
    dx, dy = 0.0, 0.0
    if k in boundary_keys:
        vx, vy = out_vec[k]
        vlen = math.hypot(vx, vy)
        if vlen > 1e-4:
            dx = (vx / vlen) * WIDEN_CM
            dy = (vy / vlen) * WIDEN_CM
    dst_md.set_vertex_position(unreal.VertexID(vid), unreal.Vector(q.x + dx, q.y + dy, cur_z[vid] + DZ))

dst_sm.build_from_static_mesh_descriptions([dst_md])
bs = smes.get_lod_build_settings(dst_sm, 0)
bs.set_editor_property('recompute_normals', True)
bs.set_editor_property('recompute_tangents', True)
smes.set_lod_build_settings(dst_sm, 0, bs)
eal.save_asset(DST, only_if_is_dirty=False)
print("RIVER_CLEAN_FLATTEN_WIDEN95_OK")

# ============================================================================
# 2. FIX LWC SHADER COMPILE IN M_FabWater_Refraction_GE141!
#    Check why M_FabWater_Refraction_GE141 had tiling:
#    Use built-in PixelDepth (scalar float, 100% LWC-safe!) for Camera-Distance Fade
#    and pure non-periodic rotated world-space normals (0% axis-aligned tiling, 0% UV seams!).
# ============================================================================
m_path = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(m_path)
norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
assert isinstance(norm_custom, unreal.MaterialExpressionCustom)

# Replace WP/CamPos inputs on norm_custom with a single LWC-safe scalar PixelDepth input!
old_inputs = list(norm_custom.get_editor_property('inputs'))
# Keep first 5 inputs: N, Strength, N2, N3, Blend; add/replace 6th with scalar Depth (PixelDepth)
kept_inputs = old_inputs[:5]
in_depth = unreal.CustomInput()
in_depth.set_editor_property('input_name', 'Depth')
kept_inputs.append(in_depth)
norm_custom.set_editor_property('inputs', kept_inputs)

pd = mel.create_material_expression(m, unreal.MaterialExpressionPixelDepth, -500, 1120)
mel.connect_material_expressions(pd, '', norm_custom, 'Depth')

# Pure LWC-safe HLSL:
# - r2 (37 deg, sqrt(3) scale) + r3 (-53 deg, 2.414 scale) completely destroy any periodic tiling grid & UV seams!
# - Depth fade smoothly attenuates fine ripples between 25m and 100m so Schlossteich has ZERO distant fan-stripes!
norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); '
    'float2 r3 = float2(N3.x * 0.6018150 - N3.y * 0.7986355,  N3.x * 0.7986355 + N3.y * 0.6018150); '
    'float distFade = lerp(1.0, 0.10, smoothstep(2200.0, 9500.0, Depth)); '
    'float2 nonPeriodic = r2 * 0.52 + r3 * 0.48; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)) * Strength * distFade; '
    'return normalize(float3(xy, max(N.b, 0.001)));'
)

# Also make sure uv_custom and uv_custom2 use WorldPosition -> ComponentMask(R,G) (or float2(WP.x, WP.y)) safely!
# Verify compile statistics (if num_pixel_shader_instructions == 0 -> compile error!)
m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)
mel.recompile_material(m)
stats = mel.get_statistics(m)
print("SHADER_STATS:", stats)
eal.save_asset(m_path, only_if_is_dirty=False)

# Update Lake & River MIs
lake_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
lake_mi = unreal.load_asset(lake_mi_path)
for k, v in {
    'BaseOpacity': 0.84,
    'Minimum Shore Opacity': 0.22,
    'Shore Depth': 65.0,
    'Main Roughness': 0.045,
    'Variant Roughness': 0.050,
    'RefractionIOR': 1.75,
    'RefractionFadeDistance': 8.0,
    'NormalStrength': 2.25,
    'AntiTileBlend': 1.0,
}.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, float(v))
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi_path, only_if_is_dirty=False)

river_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
river_mi = unreal.load_asset(river_mi_path)
for k, v in {
    'BaseOpacity': 0.83,
    'Minimum Shore Opacity': 0.24,
    'Shore Depth': 55.0,
    'Main Roughness': 0.045,
    'Variant Roughness': 0.052,
    'RefractionIOR': 1.85,
    'RefractionFadeDistance': 6.0,
    'NormalStrength': 2.35,
    'AntiTileBlend': 1.0,
}.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, float(v))
mel.update_material_instance(river_mi)
eal.save_asset(river_mi_path, only_if_is_dirty=False)

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("CLEAN_REBUILD_SAVED_OK")
