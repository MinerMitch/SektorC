import unreal, math
from collections import defaultdict

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

# ============================================================================
# 1. WIDEN CHEMNITZ RIVER BOUNDARY VERTICES HORIZONTALLY (+240cm OUTWARD)
#    keeping Z 100% level (from our already-flattened SM_Karte_v5_Wasser_GE143)
#    so the horizontal water plane cleanly intersects both steep river banks
#    with ZERO gap, ZERO floating mesh edge, ZERO angled triangles!
# ============================================================================
DST = "/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143"
dst_sm = unreal.load_asset(DST)
assert dst_sm
md = dst_sm.get_static_mesh_description(0)

# Record Slot 0 before
g0_before = []
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in md.get_polygon_vertices(p):
        g0_before.append(round(md.get_vertex_position(v).z, 3))

# Collect Chemnitz component polygons & edges (merging coincident XY positions so un-welded triangles still know true boundary!)
parent = {}
pos = {}
poly_verts = []
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    ids = []
    for v in md.get_polygon_vertices(p):
        vid = v.id_value
        if vid not in parent:
            parent[vid] = vid
            pos[vid] = md.get_vertex_position(v)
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

chemnitz_set = set(min(
    comps.values(),
    key=lambda ids: min(math.hypot(pos[i].x - 27858, pos[i].y + 3227) for i in ids)
))

# Weld by rounded XY (1cm grid) to detect true geometric boundary edges even if UVs split vertices
def xy_key(q):
    return (round(q.x), round(q.y))

key_to_vids = defaultdict(list)
for vid in chemnitz_set:
    key_to_vids[xy_key(pos[vid])].append(vid)

# Count directed/undirected edges on welded XY keys + track triangle orientation to find outward normal!
edge_polys = defaultdict(list)
for ids in poly_verts:
    if not ids or ids[0] not in chemnitz_set:
        continue
    keys = [xy_key(pos[i]) for i in ids]
    n = len(keys)
    cx = sum(k[0] for k in keys) / n
    cy = sum(k[1] for k in keys) / n
    for i in range(n):
        a, b = keys[i], keys[(i + 1) % n]
        if a == b:
            continue
        ek = (a, b) if a < b else (b, a)
        edge_polys[ek].append((a, b, cx, cy))

# For every boundary edge (belongs to only 1 polygon), compute outward 2D normal pointing AWAY from the polygon centroid!
out_vec = defaultdict(lambda: [0.0, 0.0])
boundary_keys = set()
for ek, plist in edge_polys.items():
    if len(plist) == 1:
        a, b, cx, cy = plist[0]
        ex, ey = b[0] - a[0], b[1] - a[1]
        elen = math.hypot(ex, ey)
        if elen < 1e-3:
            continue
        # Two perpendicular candidates
        nx, ny = -ey / elen, ex / elen
        mx, my = 0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])
        # Choose normal pointing AWAY from polygon centroid (cx, cy)
        if nx * (mx - cx) + ny * (my - cy) < 0:
            nx, ny = -nx, -ny
        out_vec[a][0] += nx
        out_vec[a][1] += ny
        out_vec[b][0] += nx
        out_vec[b][1] += ny
        boundary_keys.add(a)
        boundary_keys.add(b)

WIDEN_CM = 240.0
widened_count = 0
for k in boundary_keys:
    vx, vy = out_vec[k]
    vlen = math.hypot(vx, vy)
    if vlen < 1e-4:
        continue
    nx, ny = vx / vlen, vy / vlen
    for vid in key_to_vids[k]:
        q = pos[vid]
        md.set_vertex_position(unreal.VertexID(vid), unreal.Vector(q.x + nx * WIDEN_CM, q.y + ny * WIDEN_CM, q.z))
        widened_count += 1

dst_sm.build_from_static_mesh_descriptions([md])
eal.save_asset(DST, only_if_is_dirty=False)

md2 = dst_sm.get_static_mesh_description(0)
g0_after = []
for p in md2.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in md2.get_polygon_vertices(p):
        g0_after.append(round(md2.get_vertex_position(v).z, 3))
print(f"WIDENED_BOUNDARY_VERTS={widened_count} | BOUNDARY_KEYS={len(boundary_keys)} | SLOT0_UNTOUCHED={g0_before == g0_after}")

# ============================================================================
# 2. ELIMINATE ALL TILING STRIPES ON SCHLOSSTEICH + BOOST REFRACTION
#    Update norm_custom so rotated non-periodic layers dominate (0.12*N + 0.46*r2 + 0.42*r3)
#    + distance-fade small wave tiling far across the lake!
# ============================================================================
m_path = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(m_path)
norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
assert isinstance(norm_custom, unreal.MaterialExpressionCustom)

# Pure non-periodic rotated normal blend (eliminates axis-aligned diagonal fan stripes completely!)
norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); '
    'float2 r3 = float2(N3.x * 0.6018150 - N3.y * 0.7986355,  N3.x * 0.7986355 + N3.y * 0.6018150); '
    'float2 nonPeriodic = r2 * 0.52 + r3 * 0.48; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)); '
    'return normalize(float3(xy * Strength, max(N.b, 0.001)));'
)
m.set_editor_property('two_sided', False)
m.set_editor_property('refraction_method', unreal.RefractionMode.RM_PIXEL_NORMAL_OFFSET)
m.set_editor_property('refraction_depth_bias', 0.0)
mel.recompile_material(m)
eal.save_asset(m_path, only_if_is_dirty=False)

# Boost visible underwater distortion + eliminate roughness tiling on Lake & River MIs
lake_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich'
lake_mi = unreal.load_asset(lake_mi_path)
for k, v in {
    'BaseOpacity': 0.84,
    'Water Depth': 140.0,
    'Shore Depth': 65.0,
    'Minimum Shore Opacity': 0.22,
    'Main Roughness': 0.045,
    'Variant Roughness': 0.055,
    'RefractionIOR': 1.55,
    'RefractionFadeDistance': 10.0,
    'NormalStrength': 2.10,
    'AntiTileBlend': 1.0,
    'Variation Amount': 0.92,
    'Variation Scale': 4200.0,
}.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, float(v))
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi_path, only_if_is_dirty=False)

river_mi_path = '/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz'
river_mi = unreal.load_asset(river_mi_path)
for k, v in {
    'BaseOpacity': 0.83,
    'Water Depth': 110.0,
    'Shore Depth': 55.0,
    'Minimum Shore Opacity': 0.24,
    'Main Roughness': 0.045,
    'Variant Roughness': 0.058,
    'RefractionIOR': 1.62,
    'RefractionFadeDistance': 8.0,
    'NormalStrength': 2.20,
    'AntiTileBlend': 0.95,
}.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, float(v))
mel.update_material_instance(river_mi)
eal.save_asset(river_mi_path, only_if_is_dirty=False)

unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("WIDEN_AND_REFRACT_SAVED")
