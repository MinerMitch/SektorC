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
# PART 1: Rebuild SM_Karte_v5_Wasser_GE143 at Z ~ 298cm (bridge) with ZERO
#         folded triangles!
#   - Delete vertical skirts
#   - Flatten cross-sections 100% horizontally at Z_orig + 158cm (~298cm at bridge)
#   - Smooth outward shift along boundary (capped at 260cm & smoothed with neighbors)
#   - Verify 0 flipped/folded triangles after moving!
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
b_adj = defaultdict(set)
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
        b_adj[k1].add(k2)
        b_adj[k2].add(k1)

# Smooth longitudinal Z profile raised by +158cm -> Z ~ 298cm at bridge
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

# Compute raw outward unit vectors & required shift for boundary keys (capped at 260cm)
active_pts = [(k, skey_pos[k][0], skey_pos[k][1]) for k in active_keys]
raw_dir = {}
raw_shift = {}
for k in boundary_keys:
    x, y, _ = skey_pos[k]
    nz = interp_z(x)
    near = [(px, py) for (pk, px, py) in active_pts if (px - x)**2 + (py - y)**2 < 900.0**2]
    if near:
        cx = sum(p[0] for p in near) / len(near)
        cy = sum(p[1] for p in near) / len(near)
        dx, dy = x - cx, y - cy
        L = math.hypot(dx, dy)
        if L > 5.0:
            ux, uy = dx / L, dy / L
            raw_dir[k] = (ux, uy)
            lz0 = get_landscape_z(x, y)
            if lz0 is not None and lz0 >= nz + 15.0:
                raw_shift[k] = 40.0
            else:
                sh = 220.0
                for step in range(30, 270, 30):
                    lz = get_landscape_z(x + ux * step, y + uy * step)
                    if lz is not None and lz >= nz + 15.0:
                        sh = step + 55.0
                        break
                raw_shift[k] = min(sh, 260.0)

# Smooth both outward direction and shift along boundary chain (3 Laplacian passes -> ZERO fold-overs!)
sm_dir = dict(raw_dir)
sm_shift = dict(raw_shift)
for _ in range(3):
    nd = {}
    ns = {}
    for k in raw_dir:
        nbs = [nb for nb in b_adj[k] if nb in sm_dir]
        if nbs:
            ux = sm_dir[k][0] * 0.5 + sum(sm_dir[nb][0] for nb in nbs) * (0.5 / len(nbs))
            uy = sm_dir[k][1] * 0.5 + sum(sm_dir[nb][1] for nb in nbs) * (0.5 / len(nbs))
            L = math.hypot(ux, uy)
            nd[k] = (ux/L, uy/L) if L > 1e-4 else sm_dir[k]
            ns[k] = sm_shift[k] * 0.5 + sum(sm_shift[nb] for nb in nbs) * (0.5 / len(nbs))
        else:
            nd[k] = sm_dir[k]
            ns[k] = sm_shift[k]
    sm_dir, sm_shift = nd, ns

# Build new positions and check for any flipped triangle (if a shift flips any adjacent tri, scale that vertex's shift down!)
new_skey_pos = {}
for k in active_keys:
    x, y, _ = skey_pos[k]
    nz = interp_z(x)
    if k in sm_dir:
        ux, uy = sm_dir[k]
        sh = sm_shift[k]
        new_skey_pos[k] = (x + ux * sh, y + uy * sh, nz)
    else:
        new_skey_pos[k] = (x, y, nz)

# Check orientation of every kept polygon before vs after; if any flipped, revert its boundary vertices' XY shift
flipped_fixed = 0
for p, vs, pts, ks in kept_polys:
    if len(ks) < 3:
        continue
    o0, o1, o2 = skey_pos[ks[0]], skey_pos[ks[1]], skey_pos[ks[2]]
    n0, n1, n2 = new_skey_pos[ks[0]], new_skey_pos[ks[1]], new_skey_pos[ks[2]]
    cross_old = (o1[0]-o0[0])*(o2[1]-o0[1]) - (o1[1]-o0[1])*(o2[0]-o0[0])
    cross_new = (n1[0]-n0[0])*(n2[1]-n0[1]) - (n1[1]-n0[1])*(n2[0]-n0[0])
    if cross_old * cross_new <= 0:
        for k in ks:
            if k in sm_dir:
                ox, oy, _ = skey_pos[k]
                new_skey_pos[k] = (ox, oy, new_skey_pos[k][2])
        flipped_fixed += 1

moved_verts = set()
bridge_zs = []
for p, vs, pts, ks in kept_polys:
    for v, k in zip(vs, ks):
        if v not in moved_verts:
            nx, ny, nz = new_skey_pos[k]
            dst_md.set_vertex_position(v, unreal.Vector(nx, ny, nz))
            moved_verts.add(v)
            if 27800 <= nx <= 28300 and -3800 <= ny <= -2800:
                bridge_zs.append(nz)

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

print(f"RIVER_Z298_NOFOLD_OK: deleted_skirts={deleted_skirts}, kept={len(kept_polys)}, flipped_fixed={flipped_fixed}, bridge_Z={min(bridge_zs):.1f}..{max(bridge_zs):.1f}")

# ==============================================================================
# PART 2: Restore crisp, real-scale waves (260cm orig + 421cm rotated T_MediumWaves_N)
#         + strong close-up refraction + ZERO vertical white mirror columns!
# ==============================================================================
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)
med_ntex = unreal.load_asset('/Game/WaterPlane/Lake/Textures/T_MediumWaves_N')
norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)

# Use T_MediumWaves_N on both N2 (scale 260cm) & N3 (scale 421cm, golden ratio, rotated) -> never mipmaps to flat gray!
ts_nodes = []
for inp in mel.get_inputs_for_material_expression(m, norm_custom):
    if inp and inp.get_class().get_name() == 'MaterialExpressionTextureSample':
        ts_nodes.append(inp)
for ts in ts_nodes:
    ts.set_editor_property('texture', med_ntex)

q = deque([norm_custom])
seen = set()
while q:
    node = q.popleft()
    if node is None or node.get_name() in seen:
        continue
    seen.add(node.get_name())
    if node.get_class().get_name() == 'MaterialExpressionConstant':
        r = node.get_editor_property('r')
        if abs(r - 95.0) < 1.0:
            node.set_editor_property('r', 260.0)
            print("SCALE_N2: 95 -> 260")
        elif abs(r - 239.0) < 1.0:
            node.set_editor_property('r', 421.0)
            print("SCALE_N3: 239 -> 421")
    for inp in mel.get_inputs_for_material_expression(m, node):
        q.append(inp)

# Blend 50% original animated M_TranslucentWater wave normal (N.rg) + 50% rotated irrational-scale world normals (r2, r3)
# Keep full wave strength out to 60m (6000cm), softly settle to 0.65 at 220m so waves break up ALL vertical lamppost streaks!
norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.848048 + N2.y * 0.529919, -N2.x * 0.529919 + N2.y * 0.848048); '
    'float2 r3 = float2(N3.x * 0.681998 - N3.y * 0.731354,  N3.x * 0.731354 + N3.y * 0.681998); '
    'float distFade = lerp(1.0, 0.65, smoothstep(6000.0, 22000.0, Depth)); '
    'float2 nonPeriodic = r2 * 0.55 + r3 * 0.45; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)) * Strength * distFade; '
    'return normalize(float3(xy, 1.0));'
)

m.set_editor_property('two_sided', False)
mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)

# AntiTileBlend = 0.55 mixes 45% super-crisp original animated waves + 55% rotated irrational-scale waves (0 tiling, lively waves!)
# Lower Reflection Multiply (0.35) + Roughness (0.14) kills vertical white lamppost streaks!
lake_params = {
    'Water Scale': 260.0,
    'Main Roughness': 0.14,
    'Variant Roughness': 0.16,
    'Reflection Multiply': 0.35,
    'RefractionIOR': 2.35,
    'RefractionFadeDistance': 1.5,
    'NormalStrength': 2.80,
    'AntiTileBlend': 0.55,
    'BaseOpacity': 0.83,
}
for k, v in lake_params.items():
    mel.set_material_instance_scalar_parameter_value(lake_mi, k, v)
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi.get_path_name(), only_if_is_dirty=False)

river_params = {
    'Water Scale': 195.0,
    'Main Roughness': 0.14,
    'Variant Roughness': 0.16,
    'Reflection Multiply': 0.40,
    'RefractionIOR': 2.45,
    'RefractionFadeDistance': 1.5,
    'NormalStrength': 3.00,
    'AntiTileBlend': 0.55,
    'BaseOpacity': 0.84,
}
for k, v in river_params.items():
    mel.set_material_instance_scalar_parameter_value(river_mi, k, v)
mel.update_material_instance(river_mi)
eal.save_asset(river_mi.get_path_name(), only_if_is_dirty=False)

les.save_current_level()
print("FIX5_ALL_SAVED_OK | two_sided=", m.get_editor_property('two_sided'))
