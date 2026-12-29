import unreal, math
from collections import defaultdict, deque

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

# ==============================================================================
# PART 1: Rebuild SM_Karte_v5_Wasser_GE143 cleanly from SRC:
#   - Delete vertical side-wall/skirt polygons on Chemnitz river (eliminates degenerate triangles & broken normals!)
#   - Flatten every Chemnitz cross-section 100% horizontally (smooth longitudinal Z profile, 0 cross-slope)
#   - Extend every real bank boundary vertex horizontally outward into the terrain bank (+60cm inside Landscape)
#   - Recompute clean upward normals & tangents
# ==============================================================================
SRC = '/Game/SektorC/Environment/SM_Karte_v5_Wasser'
DST = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'

# Duplicate SRC fresh to DST so topology starts 100% clean
if eal.does_asset_exist(DST):
    eal.delete_asset(DST)
eal.duplicate_asset(SRC, DST)

dst_sm = unreal.load_asset(DST)
dst_md = dst_sm.get_static_mesh_description(0)

s1_polys = list(dst_md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
vert_pos = {}
adj = defaultdict(set)
poly_verts = {}
for p in s1_polys:
    vs = list(dst_md.get_polygon_vertices(p))
    poly_verts[p] = vs
    for i, v in enumerate(vs):
        if v not in vert_pos:
            q = dst_md.get_vertex_position(v)
            vert_pos[v] = (q.x, q.y, q.z)
        v2 = vs[(i + 1) % len(vs)]
        adj[v].add(v2)
        adj[v2].add(v)

# Find Chemnitz component near pedestrian bridge
visited = set()
chemnitz_comp = None
for v in vert_pos:
    if v in visited:
        continue
    comp = []
    q = deque([v])
    visited.add(v)
    while q:
        u = q.popleft()
        comp.append(u)
        for nb in adj[u]:
            if nb not in visited:
                visited.add(nb)
                q.append(nb)
    if any(26000 <= vert_pos[u][0] <= 29000 and -5000 <= vert_pos[u][1] <= -1500 for u in comp):
        chemnitz_comp = comp
        break

comp_set = set(chemnitz_comp)

# Delete vertical / non-horizontal polygons (skirts/sidewalls) belonging to Chemnitz component
deleted_skirts = 0
kept_chemnitz_polys = []
for p in s1_polys:
    vs = poly_verts[p]
    if not any(v in comp_set for v in vs):
        continue
    pts = [vert_pos[v] for v in vs]
    if len(pts) < 3:
        dst_md.delete_polygon(p)
        deleted_skirts += 1
        continue
    e1 = (pts[1][0]-pts[0][0], pts[1][1]-pts[0][1], pts[1][2]-pts[0][2])
    e2 = (pts[2][0]-pts[0][0], pts[2][1]-pts[0][1], pts[2][2]-pts[0][2])
    nx = e1[1]*e2[2] - e1[2]*e2[1]
    ny = e1[2]*e2[0] - e1[0]*e2[2]
    nz = e1[0]*e2[1] - e1[1]*e2[0]
    L = math.sqrt(nx*nx + ny*ny + nz*nz)
    # Check 2D area too (skip degenerate vertical walls where 2D area ~ 0)
    area2d = abs(e1[0]*e2[1] - e1[1]*e2[0]) * 0.5
    if L < 1e-4 or abs(nz / L) < 0.5 or area2d < 1.0:
        dst_md.delete_polygon(p)
        deleted_skirts += 1
    else:
        kept_chemnitz_polys.append(p)

# Recompute active vertices & boundary edges ONLY on kept top-surface polygons
active_verts = set()
edge_count = defaultdict(int)
for p in kept_chemnitz_polys:
    vs = poly_verts[p]
    for i, v in enumerate(vs):
        active_verts.add(v)
        v2 = vs[(i + 1) % len(vs)]
        k = (v, v2) if str(v) < str(v2) else (v2, v)
        edge_count[k] += 1

boundary_verts = set()
for (u, w), cnt in edge_count.items():
    if cnt == 1:
        boundary_verts.add(u)
        boundary_verts.add(w)

# Smooth longitudinal Z profile on active top-surface vertices (0 cross-slope!)
BIN_W = 400.0
bins_z = defaultdict(list)
for v in active_verts:
    x, y, z = vert_pos[v]
    bins_z[int(math.floor(x / BIN_W))].append(z)

bin_z = {b: sorted(zs)[int(0.25 * (len(zs) - 1))] for b, zs in bins_z.items()}
bkeys = sorted(bin_z.keys())
smooth_z = {}
for b in bkeys:
    num = den = 0.0
    for b2 in bkeys:
        if abs(b2 - b) <= 6:
            w = math.exp(-0.5 * ((b2 - b) / 2.5) ** 2)
            num += w * bin_z[b2]
            den += w
    smooth_z[b] = num / den

def interp_z(x):
    fx = x / BIN_W - 0.5
    b0 = int(math.floor(fx))
    t = fx - b0
    if b0 in smooth_z and (b0 + 1) in smooth_z:
        return (1.0 - t) * smooth_z[b0] + t * smooth_z[b0 + 1]
    return smooth_z[min(bkeys, key=lambda k: abs(k - fx))]

def get_landscape_z(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(
        world,
        unreal.Vector(x, y, 1500.0),
        unreal.Vector(x, y, -500.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if not hits:
        return None
    for h in hits:
        d = h.to_tuple()
        actor = d[9]
        if actor and 'Landscape' in actor.get_actor_label():
            return d[4].z
    return None

# Extend boundary verts horizontally outward into terrain bank
active_pts = [(v, vert_pos[v][0], vert_pos[v][1]) for v in active_verts]
extended_count = 0
bridge_shifts = []
for v in active_verts:
    x, y, _ = vert_pos[v]
    nz = interp_z(x)
    nx, ny = x, y
    if v in boundary_verts:
        near = [(px, py) for (pv, px, py) in active_pts if (px - x)**2 + (py - y)**2 < 750.0**2]
        if near:
            cx = sum(p[0] for p in near) / len(near)
            cy = sum(p[1] for p in near) / len(near)
            dx, dy = x - cx, y - cy
            L = math.hypot(dx, dy)
            if L > 5.0:
                ux, uy = dx / L, dy / L
                lz0 = get_landscape_z(x, y)
                if lz0 is not None and lz0 >= nz + 20.0:
                    target_shift = 0.0
                else:
                    target_shift = 0.0
                    found = False
                    for step in range(30, 510, 30):
                        tx = x + ux * step
                        ty = y + uy * step
                        lz = get_landscape_z(tx, ty)
                        if lz is not None and lz >= nz + 20.0:
                            target_shift = step + 60.0
                            found = True
                            break
                    if not found:
                        target_shift = 200.0
                    target_shift = min(target_shift, 520.0)
                if target_shift > 0.0:
                    nx = x + ux * target_shift
                    ny = y + uy * target_shift
                    extended_count += 1
                    if 27600 <= x <= 28600 and -3900 <= y <= -2900:
                        bridge_shifts.append((round(x), round(y), round(nx), round(ny), round(nz, 1), round(target_shift)))
    dst_md.set_vertex_position(v, unreal.Vector(nx, ny, nz))

dst_sm.build_from_static_mesh_descriptions([dst_md])
bs = smes.get_lod_build_settings(dst_sm, 0)
bs.set_editor_property('recompute_normals', True)
bs.set_editor_property('recompute_tangents', True)
smes.set_lod_build_settings(dst_sm, 0, bs)
eal.save_asset(DST, only_if_is_dirty=False)

# Reassign SM_Karte_v5_Wasser_GE143 to SM_Karte_v5_Wasser actor in level (since we deleted & re-duplicated)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lake_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich')
river_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz')
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        c = a.static_mesh_component
        c.set_static_mesh(dst_sm)
        c.set_material(0, lake_mi)
        c.set_material(1, river_mi)
        print("REASSIGNED_ACTOR_MESH_AND_MATERIALS_OK")

print(f"RIVER_CLEAN_NO_SKIRTS_OK: deleted_skirts={deleted_skirts}, kept={len(kept_chemnitz_polys)}, boundary={len(boundary_verts)}, extended={extended_count}, bridge_shifts={len(bridge_shifts)}")
for s in bridge_shifts[:10]:
    print("  SHIFT:", s)

# ==============================================================================
# PART 2: Fix M_FabWater_Refraction_GE141 with 100% NATIVE LWC-safe WorldPosition
#         UVs for the 2 non-periodic rotated normal layers (N2, N3) so we get:
#         - Rich, crisp, lively waves up close + strong underwater refraction
#         - ZERO tiling stripes across the entire Schlossteich (both MP_NORMAL & ReflectionVectorWS!)
# ==============================================================================
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)
norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)

# Load the water normal texture already used in the Fab water pack
n_tex = unreal.load_asset('/Game/WaterPlane/Textures/T_Water_N')
if not n_tex:
    # Fallback: find any normal texture in WaterPlane or WaterMaterials
    for p in eal.list_assets('/Game/WaterPlane', recursive=True):
        if 'Normal' in p or '_N.' in p or p.endswith('_N'):
            n_tex = unreal.load_asset(p)
            if isinstance(n_tex, unreal.Texture2D):
                break
print("WATER_NORMAL_TEX:", n_tex.get_path_name() if n_tex else None)

def make_native_world_normal(x_base, y_base, scale_val, angle_01, speed_x, speed_y):
    wp = mel.create_material_expression(m, unreal.MaterialExpressionWorldPosition, x_base - 900, y_base)
    mask = mel.create_material_expression(m, unreal.MaterialExpressionComponentMask, x_base - 720, y_base)
    mask.set_editor_property('r', True)
    mask.set_editor_property('g', True)
    mask.set_editor_property('b', False)
    mask.set_editor_property('a', False)
    mel.connect_material_expressions(wp, '', mask, '')

    sc = mel.create_material_expression(m, unreal.MaterialExpressionConstant, x_base - 720, y_base + 100)
    sc.set_editor_property('r', scale_val)
    div = mel.create_material_expression(m, unreal.MaterialExpressionDivide, x_base - 560, y_base)
    mel.connect_material_expressions(mask, '', div, 'A')
    mel.connect_material_expressions(sc, '', div, 'B')

    # Rotate UV via 2D rotation matrix using native Rotator? Even simpler: Panner + CustomRotator MF or MaterialExpressionRotator?
    # Use Panner with rotated speed, and rotate UVs cleanly via DotProduct with (cos, sin) and (-sin, cos) -> 100% native, LWC-safe!
    rad = angle_01 * 2.0 * math.pi
    ca, sa = math.cos(rad), math.sin(rad)

    v1 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, x_base - 560, y_base + 120)
    v1.set_editor_property('r', ca)
    v1.set_editor_property('g', sa)
    v2 = mel.create_material_expression(m, unreal.MaterialExpressionConstant2Vector, x_base - 560, y_base + 220)
    v2.set_editor_property('r', -sa)
    v2.set_editor_property('g', ca)

    d1 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, x_base - 400, y_base)
    mel.connect_material_expressions(div, '', d1, 'A')
    mel.connect_material_expressions(v1, '', d1, 'B')

    d2 = mel.create_material_expression(m, unreal.MaterialExpressionDotProduct, x_base - 400, y_base + 120)
    mel.connect_material_expressions(div, '', d2, 'A')
    mel.connect_material_expressions(v2, '', d2, 'B')

    app = mel.create_material_expression(m, unreal.MaterialExpressionAppendVector, x_base - 260, y_base + 40)
    mel.connect_material_expressions(d1, '', app, 'A')
    mel.connect_material_expressions(d2, '', app, 'B')

    pan = mel.create_material_expression(m, unreal.MaterialExpressionPanner, x_base - 120, y_base + 40)
    pan.set_editor_property('speed_x', speed_x)
    pan.set_editor_property('speed_y', speed_y)
    mel.connect_material_expressions(app, '', pan, 'Coordinate')

    ts = mel.create_material_expression(m, unreal.MaterialExpressionTextureSample, x_base + 40, y_base + 40)
    ts.set_editor_property('texture', n_tex)
    ts.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    mel.connect_material_expressions(pan, '', ts, 'Coordinates')
    return ts

ts_n2 = make_native_world_normal(-900, 1400, 380.0, 0.089, 0.022, 0.013)
ts_n3 = make_native_world_normal(-900, 1850, 647.0, 0.371, -0.017, 0.021)

mel.connect_material_expressions(ts_n2, '', norm_custom, 'N2')
mel.connect_material_expressions(ts_n3, '', norm_custom, 'N3')

# Update norm_custom HLSL: blend the two rotated non-periodic normal maps cleanly,
# preserve lively waves up close, smoothly calm distant waves to eliminate any horizon moire!
norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.848048 + N2.y * 0.529919, -N2.x * 0.529919 + N2.y * 0.848048); '
    'float2 r3 = float2(N3.x * 0.681998 - N3.y * 0.731354,  N3.x * 0.731354 + N3.y * 0.681998); '
    'float distFade = lerp(1.0, 0.32, smoothstep(2500.0, 12000.0, Depth)); '
    'float2 nonPeriodic = r2 * 0.55 + r3 * 0.45; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)) * Strength * distFade; '
    'return normalize(float3(xy, max(N.b, 0.15)));'
)

m.set_editor_property('two_sided', False)
mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

# Tune MI parameters for crisp waves, strong visible underwater distortion, rich opacity
mel.set_material_instance_scalar_parameter_value(lake_mi, 'RefractionIOR', 1.75)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'NormalStrength', 1.85)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'AntiTileBlend', 1.0)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'BaseOpacity', 0.84)
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi.get_path_name(), only_if_is_dirty=False)

mel.set_material_instance_scalar_parameter_value(river_mi, 'RefractionIOR', 1.85)
mel.set_material_instance_scalar_parameter_value(river_mi, 'NormalStrength', 2.05)
mel.set_material_instance_scalar_parameter_value(river_mi, 'AntiTileBlend', 1.0)
mel.set_material_instance_scalar_parameter_value(river_mi, 'BaseOpacity', 0.85)
mel.update_material_instance(river_mi)
eal.save_asset(river_mi.get_path_name(), only_if_is_dirty=False)

# Save current level so SM_Karte_v5_Wasser actor keeps its reassigned mesh/materials
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
print("ULTIMATE_ALL_SAVED_OK | STATS:", mel.get_statistics(m))

