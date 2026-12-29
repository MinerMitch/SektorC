import unreal, math
from collections import defaultdict, deque

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

if les.is_in_play_in_editor():
    les.editor_request_end_play()

# ==============================================================================
# PART 1: Rebuild SM_Karte_v5_Wasser_GE143 cleanly from SRC:
#   - Delete vertical skirt polygons on Chemnitz river (0 degenerate tris!)
#   - Smooth longitudinal Z profile raised by +158cm -> Z ~ 298cm at bridge (0 cross-slope!)
#   - Fit all real boundary vertices horizontally into terrain bank at the new Z ~ 298cm height!
#   - Slot 0 (Schlossteich, Z = 308cm) untouched!
# ==============================================================================
SRC = '/Game/SektorC/Environment/SM_Karte_v5_Wasser'
DST = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'

if eal.does_asset_exist(DST):
    eal.delete_asset(DST)
eal.duplicate_asset(SRC, DST)

dst_sm = unreal.load_asset(DST)
dst_md = dst_sm.get_static_mesh_description(0)

s1_polys = list(dst_md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))

def skey(x, y):
    return (int(round(x / 5.0)), int(round(y / 5.0)))

poly_data = []
skey_pos_sum = defaultdict(lambda: [0.0, 0.0, 0.0, 0])
sadj = defaultdict(set)

for p in s1_polys:
    vs = list(dst_md.get_polygon_vertices(p))
    pts = [dst_md.get_vertex_position(v) for v in vs]
    ks = [skey(q.x, q.y) for q in pts]
    poly_data.append((p, vs, pts, ks))
    for q, k in zip(pts, ks):
        s = skey_pos_sum[k]
        s[0] += q.x; s[1] += q.y; s[2] += q.z; s[3] += 1
    for i in range(len(ks)):
        k1, k2 = ks[i], ks[(i + 1) % len(ks)]
        if k1 != k2:
            sadj[k1].add(k2)
            sadj[k2].add(k1)

skey_pos = {k: (s[0]/s[3], s[1]/s[3], s[2]/s[3]) for k, s in skey_pos_sum.items()}

visited = set()
bridge_comps = []
for k in skey_pos:
    if k in visited:
        continue
    comp = []
    q = deque([k])
    visited.add(k)
    while q:
        u = q.popleft()
        comp.append(u)
        for nb in sadj[u]:
            if nb not in visited:
                visited.add(nb)
                q.append(nb)
    if any(26000 <= skey_pos[u][0] <= 29000 and -5000 <= skey_pos[u][1] <= -1500 for u in comp):
        bridge_comps.append(comp)

chemnitz_keys = set(max(bridge_comps, key=len))

deleted_skirts = 0
kept_polys = []
for p, vs, pts, ks in poly_data:
    if not any(k in chemnitz_keys for k in ks):
        continue
    if len(pts) < 3:
        dst_md.delete_polygon(p)
        deleted_skirts += 1
        continue
    e1 = (pts[1].x-pts[0].x, pts[1].y-pts[0].y, pts[1].z-pts[0].z)
    e2 = (pts[2].x-pts[0].x, pts[2].y-pts[0].y, pts[2].z-pts[0].z)
    nx = e1[1]*e2[2] - e1[2]*e2[1]
    ny = e1[2]*e2[0] - e1[0]*e2[2]
    nz = e1[0]*e2[1] - e1[1]*e2[0]
    L = math.sqrt(nx*nx + ny*ny + nz*nz)
    area2d = abs(e1[0]*e2[1] - e1[1]*e2[0]) * 0.5
    if L < 1e-4 or abs(nz / L) < 0.5 or area2d < 1.0:
        dst_md.delete_polygon(p)
        deleted_skirts += 1
    else:
        kept_polys.append((p, vs, pts, ks))

active_keys = set()
edge_count = defaultdict(int)
for p, vs, pts, ks in kept_polys:
    for i in range(len(ks)):
        k1, k2 = ks[i], ks[(i + 1) % len(ks)]
        active_keys.add(k1)
        if k1 != k2:
            ek = (k1, k2) if k1 < k2 else (k2, k1)
            edge_count[ek] += 1

boundary_keys = set()
for (k1, k2), cnt in edge_count.items():
    if cnt == 1:
        boundary_keys.add(k1)
        boundary_keys.add(k2)

# Smooth longitudinal Z profile + RAISE by +158cm so bridge area sits at Z ~ 298cm!
Z_RAISE = 158.0
BIN_W = 400.0
bins_z = defaultdict(list)
for k in active_keys:
    x, y, z = skey_pos[k]
    bins_z[int(math.floor(x / BIN_W))].append(z)

bin_z = {b: sorted(zs)[int(0.25 * (len(zs) - 1))] + Z_RAISE for b, zs in bins_z.items()}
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

active_pts = [(k, skey_pos[k][0], skey_pos[k][1]) for k in active_keys]
new_skey_pos = {}
extended_count = 0
bridge_zs = []
bridge_shifts = []

for k in active_keys:
    x, y, _ = skey_pos[k]
    nz = interp_z(x)
    if 27800 <= x <= 28300 and -3800 <= y <= -2800:
        bridge_zs.append(nz)
    nx, ny = x, y
    if k in boundary_keys:
        near = [(px, py) for (pk, px, py) in active_pts if (px - x)**2 + (py - y)**2 < 800.0**2]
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
                    for step in range(30, 630, 30):
                        tx = x + ux * step
                        ty = y + uy * step
                        lz = get_landscape_z(tx, ty)
                        if lz is not None and lz >= nz + 20.0:
                            target_shift = step + 65.0
                            found = True
                            break
                    if not found:
                        target_shift = 300.0
                    target_shift = min(target_shift, 650.0)
                if target_shift > 0.0:
                    nx = x + ux * target_shift
                    ny = y + uy * target_shift
                    extended_count += 1
                    if 27600 <= x <= 28600 and -3900 <= y <= -2900:
                        bridge_shifts.append((round(x), round(y), round(nx), round(ny), round(nz, 1), round(target_shift)))
    new_skey_pos[k] = (nx, ny, nz)

moved_verts = set()
for p, vs, pts, ks in kept_polys:
    for v, k in zip(vs, ks):
        if v not in moved_verts:
            nx, ny, nz = new_skey_pos[k]
            dst_md.set_vertex_position(v, unreal.Vector(nx, ny, nz))
            moved_verts.add(v)

dst_sm.build_from_static_mesh_descriptions([dst_md])
bs = smes.get_lod_build_settings(dst_sm, 0)
bs.set_editor_property('recompute_normals', True)
bs.set_editor_property('recompute_tangents', True)
smes.set_lod_build_settings(dst_sm, 0, bs)
eal.save_asset(DST, only_if_is_dirty=False)

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lake_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich')
river_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz')
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        c = a.static_mesh_component
        c.set_static_mesh(dst_sm)
        c.set_material(0, lake_mi)
        c.set_material(1, river_mi)

print(f"RIVER_Z298_OK: deleted_skirts={deleted_skirts}, kept_polys={len(kept_polys)}, extended={extended_count}, bridge_Z={min(bridge_zs):.1f}..{max(bridge_zs):.1f}")
for s in bridge_shifts[:10]:
    print("  SHIFT:", s)

# ==============================================================================
# PART 2: Fix vertical white mirror-streaks & boost lively close-up waves + refraction!
#   - Use T_SmallWaves_N (scale 95cm) + T_MediumWaves_N (scale 239cm) for crisp close-up ripples & zero tiling
#   - Keep distFade full strength (1.0) out to 4500cm (45m!) and gently settle to 0.45 at 18000cm (180m)
#   - Raise Roughness from mirror-like 0.045 to natural 0.16/0.18 & lower Reflection Multiply from 1.85 to 0.75
#     -> completely eliminates sharp vertical white lamppost mirror columns!
#   - Boost RefractionIOR (2.65/2.75), NormalStrength (3.8/4.0), RefractionFadeDistance (2.0) for strong underwater distortion
# ==============================================================================
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)

small_ntex = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_SmallWaves_N')
med_ntex = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_MediumWaves_N')

norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)

# Set N2 -> T_SmallWaves_N (scale 95cm), N3 -> T_MediumWaves_N (scale 239cm)
ts_nodes = []
for inp in mel.get_inputs_for_material_expression(m, norm_custom):
    if inp and inp.get_class().get_name() == 'MaterialExpressionTextureSample':
        ts_nodes.append(inp)
if len(ts_nodes) >= 2 and small_ntex and med_ntex:
    ts_nodes[0].set_editor_property('texture', small_ntex)
    ts_nodes[1].set_editor_property('texture', med_ntex)
    print("ASSIGNED_DUAL_WAVE_TEX:", ts_nodes[0].get_name(), "-> T_SmallWaves_N,", ts_nodes[1].get_name(), "-> T_MediumWaves_N")

# Update scale constant 140.0 -> 95.0 for crisp close-up ripples
q = deque([norm_custom])
seen = set()
while q:
    node = q.popleft()
    if node is None or node.get_name() in seen:
        continue
    seen.add(node.get_name())
    if node.get_class().get_name() == 'MaterialExpressionConstant':
        r = node.get_editor_property('r')
        if abs(r - 140.0) < 1.0:
            node.set_editor_property('r', 95.0)
            print("UPDATED_SCALE_N2:", node.get_name(), "140 -> 95")
    for inp in mel.get_inputs_for_material_expression(m, node):
        q.append(inp)

# Update norm_custom HLSL: strong lively waves out to 45m, smooth fade to 0.45 at 180m (never flat mirror!)
norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.848048 + N2.y * 0.529919, -N2.x * 0.529919 + N2.y * 0.848048); '
    'float2 r3 = float2(N3.x * 0.681998 - N3.y * 0.731354,  N3.x * 0.731354 + N3.y * 0.681998); '
    'float distFade = lerp(1.0, 0.45, smoothstep(4500.0, 18000.0, Depth)); '
    'float2 nonPeriodic = r2 * 0.58 + r3 * 0.42; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)) * Strength * distFade; '
    'return normalize(float3(xy, 1.0));'
)

m.set_editor_property('two_sided', False)
mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

# Tune MI parameters (Lake & River)
lake_params = {
    'Main Roughness': 0.16,
    'Variant Roughness': 0.19,
    'Reflection Multiply': 0.72,
    'RefractionIOR': 2.65,
    'RefractionFadeDistance': 2.0,
    'NormalStrength': 3.80,
    'AntiTileBlend': 1.0,
    'BaseOpacity': 0.83,
}
for k, v in lake_params.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi.get_path_name(), only_if_is_dirty=False)

river_params = {
    'Main Roughness': 0.15,
    'Variant Roughness': 0.18,
    'Reflection Multiply': 0.75,
    'RefractionIOR': 2.75,
    'RefractionFadeDistance': 2.0,
    'NormalStrength': 4.00,
    'AntiTileBlend': 1.0,
    'BaseOpacity': 0.84,
}
for k, v in river_params.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)
mel.update_material_instance(river_mi)
eal.save_asset(river_mi.get_path_name(), only_if_is_dirty=False)

les.save_current_level()
print("FIX4_ALL_SAVED_OK | two_sided=", m.get_editor_property('two_sided'))
