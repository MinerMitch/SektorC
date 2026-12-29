import unreal, math
from collections import defaultdict, deque

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

# Ensure PIE is stopped first
if les.is_in_play_in_editor():
    les.editor_request_end_play()

# ==============================================================================
# PART 1: Rebuild SM_Karte_v5_Wasser_GE143 cleanly from SRC:
#   - Pick the LARGEST Slot-1 component near the pedestrian bridge (Chemnitz river!)
#   - Delete vertical side-wall/skirt polygons on Chemnitz river (eliminates degenerate triangles & broken normals!)
#   - Flatten every Chemnitz cross-section 100% horizontally (smooth longitudinal Z profile, 0 cross-slope)
#   - Extend every real bank boundary vertex horizontally outward into the terrain bank (+60cm inside Landscape)
#   - Recompute clean upward normals & tangents
# ==============================================================================
SRC = '/Game/SektorC/Environment/SM_Karte_v5_Wasser'
DST = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'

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

# Find ALL components touching the bridge area and pick the LARGEST (real Chemnitz river!)
visited = set()
bridge_comps = []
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
        bridge_comps.append(comp)

chemnitz_comp = max(bridge_comps, key=len)
comp_set = set(chemnitz_comp)
print(f"FOUND_CHEMNITZ_COMP: verts={len(chemnitz_comp)} (out of {len(bridge_comps)} nearby comps)")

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

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lake_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich')
river_mi = unreal.load_asset('/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz')
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SM_Karte_v5_Wasser':
        c = a.static_mesh_component
        c.set_static_mesh(dst_sm)
        c.set_material(0, lake_mi)
        c.set_material(1, river_mi)

print(f"RIVER_CLEAN_FINAL_OK: deleted_skirts={deleted_skirts}, kept={len(kept_chemnitz_polys)}, boundary={len(boundary_verts)}, extended={extended_count}, bridge_shifts={len(bridge_shifts)}")
for s in bridge_shifts[:10]:
    print("  SHIFT:", s)

# ==============================================================================
# PART 2: Swap T_Detail_Rocky_N on our 2 anti-tile TextureSamples to the REAL
#         water normal texture from M_TranslucentWater, and boost close-up
#         wave refraction clearly!
# ==============================================================================
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)

# Find the original water normal texture in /Game/WaterPlane or /Game/WaterMaterials
water_ntex = None
for folder in ['/Game/WaterPlane/Translucent', '/Game/WaterPlane', '/Game/WaterMaterials']:
    for p in eal.list_assets(folder, recursive=True):
        low = p.lower()
        if ('normal' in low or '_n.' in low or low.endswith('_n')) and 'rock' not in low and 'sand' not in low and 'brick' not in low:
            obj = unreal.load_asset(p)
            if isinstance(obj, unreal.Texture2D):
                water_ntex = obj
                break
    if water_ntex:
        break
print("REAL_WATER_NTEX:", water_ntex.get_path_name() if water_ntex else None)

# Update our two newly created TextureSample nodes (N2, N3) to use water_ntex
norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
if water_ntex:
    for inp in mel.get_inputs_for_material_expression(m, norm_custom):
        if inp and inp.get_class().get_name() == 'MaterialExpressionTextureSample':
            inp.set_editor_property('texture', water_ntex)
            print("UPDATED_TS_TEX:", inp.get_name(), "->", water_ntex.get_name())

# Boost RefractionIOR & NormalStrength for clearly visible, wavy underwater distortion
mel.set_material_instance_scalar_parameter_value(lake_mi, 'RefractionIOR', 2.15)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'NormalStrength', 2.35)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'AntiTileBlend', 1.0)
mel.set_material_instance_scalar_parameter_value(lake_mi, 'BaseOpacity', 0.84)
mel.update_material_instance(lake_mi)
eal.save_asset(lake_mi.get_path_name(), only_if_is_dirty=False)

mel.set_material_instance_scalar_parameter_value(river_mi, 'RefractionIOR', 2.25)
mel.set_material_instance_scalar_parameter_value(river_mi, 'NormalStrength', 2.55)
mel.set_material_instance_scalar_parameter_value(river_mi, 'AntiTileBlend', 1.0)
mel.set_material_instance_scalar_parameter_value(river_mi, 'BaseOpacity', 0.85)
mel.update_material_instance(river_mi)
eal.save_asset(river_mi.get_path_name(), only_if_is_dirty=False)

m.set_editor_property('two_sided', False)
mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)
les.save_current_level()
print("ULTIMATE2_SAVED_OK")
