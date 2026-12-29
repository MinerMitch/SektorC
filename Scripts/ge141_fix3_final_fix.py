import unreal, math
from collections import defaultdict, deque

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

SRC = '/Game/SektorC/Environment/SM_Karte_v5_Wasser'
DST = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'

src_sm = unreal.load_asset(SRC)
dst_sm = unreal.load_asset(DST)
src_md = src_sm.get_static_mesh_description(0)
dst_md = dst_sm.get_static_mesh_description(0)

# 1) Copy Slot 0 & Slot 1 clean from SRC, flatten Chemnitz cross-sections,
#    and extend boundary verts horizontally until they cleanly penetrate the terrain bank!
s1_polys = list(src_md.get_polygon_group_polygons(unreal.PolygonGroupID(1)))
vert_pos = {}
adj = defaultdict(set)
edge_count = defaultdict(int)
for p in s1_polys:
    vs = list(src_md.get_polygon_vertices(p))
    for i, v in enumerate(vs):
        if v not in vert_pos:
            q = src_md.get_vertex_position(v)
            vert_pos[v] = (q.x, q.y, q.z)
        v2 = vs[(i + 1) % len(vs)]
        adj[v].add(v2)
        adj[v2].add(v)
        edge_count[tuple(sorted((v, v2), key=lambda x: str(x)))] += 1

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

# Smooth longitudinal Z profile (0 cross-slope!)
BIN_W = 400.0
bins = defaultdict(list)
for v in chemnitz_comp:
    x, y, z = vert_pos[v]
    bins[int(math.floor(x / BIN_W))].append(z)

bin_z = {}
for b, zs in bins.items():
    zs_sorted = sorted(zs)
    bin_z[b] = zs_sorted[int(0.20 * (len(zs_sorted) - 1))]

bkeys = sorted(bin_z.keys())
smooth_z = {}
for b in bkeys:
    num = 0.0
    den = 0.0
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
    nb = min(bkeys, key=lambda k: abs(k - fx))
    return smooth_z[nb]

# Identify boundary vertices of Chemnitz component
boundary_verts = set()
for (u, w), cnt in edge_count.items():
    if cnt == 1 and u in comp_set and w in comp_set:
        boundary_verts.add(u)
        boundary_verts.add(w)

# Helper: find ground (Landscape) Z at (x, y) by tracing downward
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

# Compute new positions
new_pos = {}
extended_count = 0
max_ext = 0.0
for v in chemnitz_comp:
    x, y, _ = vert_pos[v]
    nz = interp_z(x)
    nx, ny = x, y
    if v in boundary_verts:
        interior_nbs = [u for u in adj[v] if u not in boundary_verts]
        if not interior_nbs:
            interior_nbs = list(adj[v])
        if interior_nbs:
            cx = sum(vert_pos[u][0] for u in interior_nbs) / len(interior_nbs)
            cy = sum(vert_pos[u][1] for u in interior_nbs) / len(interior_nbs)
            dx, dy = x - cx, y - cy
            L = math.hypot(dx, dy)
            if L > 1e-3:
                ux, uy = dx / L, dy / L
                target_shift = 60.0
                for step in range(0, 440, 40):
                    tx = x + ux * step
                    ty = y + uy * step
                    lz = get_landscape_z(tx, ty)
                    if lz is not None and lz >= nz + 20.0:
                        target_shift = step + 60.0
                        break
                else:
                    target_shift = 320.0
                target_shift = min(target_shift, 440.0)
                nx = x + ux * target_shift
                ny = y + uy * target_shift
                extended_count += 1
                if target_shift > max_ext:
                    max_ext = target_shift
    new_pos[v] = (nx, ny, nz)

for p in dst_md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    for v in dst_md.get_polygon_vertices(p):
        if v in new_pos:
            nx, ny, nz = new_pos[v]
            dst_md.set_vertex_position(v, unreal.Vector(nx, ny, nz))
        elif v in vert_pos:
            ox, oy, oz = vert_pos[v]
            dst_md.set_vertex_position(v, unreal.Vector(ox, oy, oz))

dst_sm.build_from_static_mesh_descriptions([dst_md])
bs = smes.get_lod_build_settings(dst_sm, 0)
bs.set_editor_property('recompute_normals', True)
bs.set_editor_property('recompute_tangents', True)
smes.set_lod_build_settings(dst_sm, 0, bs)
eal.save_asset(DST, only_if_is_dirty=False)
print(f"RIVER_TERRAIN_FIT_OK: extended={extended_count}, max_ext={max_ext:.1f}cm")

# 2) Fix ReflectionVectorWS in M_FabWater_Refraction_GE141 so cubemap reflection ALSO uses anti-tiled, distance-faded normal!
M_PATH = '/Game/SektorC/FabWater_GE141/M_FabWater_Refraction_GE141'
m = unreal.load_asset(M_PATH)

norm_custom = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_NORMAL)
norm_custom.set_editor_property(
    'code',
    'float2 r2 = float2(N2.x * 0.7986355 + N2.y * 0.6018150, -N2.x * 0.6018150 + N2.y * 0.7986355); '
    'float2 r3 = float2(N3.x * 0.6018150 - N3.y * 0.7986355,  N3.x * 0.7986355 + N3.y * 0.6018150); '
    'float distFade = lerp(1.0, 0.12, smoothstep(1800.0, 8000.0, Depth)); '
    'float2 nonPeriodic = r2 * 0.52 + r3 * 0.48; '
    'float2 xy = lerp(N.rg, nonPeriodic, saturate(Blend)) * Strength * distFade; '
    'return normalize(float3(xy, max(N.b, 0.001)));'
)

# Find MaterialExpressionReflectionVectorWS_0 in the graph via BFS from MP_BASE_COLOR
refl_ws = None
bc = mel.get_material_property_input_node(m, unreal.MaterialProperty.MP_BASE_COLOR)
q = deque([bc])
seen = set()
while q:
    node = q.popleft()
    if node is None or node.get_name() in seen:
        continue
    seen.add(node.get_name())
    if node.get_class().get_name() == 'MaterialExpressionReflectionVectorWS':
        refl_ws = node
        break
    for inp in mel.get_inputs_for_material_expression(m, node):
        q.append(inp)

print("FOUND_REFL_WS:", refl_ws.get_name() if refl_ws else None)
if refl_ws is not None:
    xf = mel.create_material_expression(m, unreal.MaterialExpressionTransform, -100, 700)
    xf.set_editor_property('transform_source_type', unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_TANGENT)
    xf.set_editor_property('transform_type', unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD)
    mel.connect_material_expressions(norm_custom, '', xf, '')
    mel.connect_material_expressions(xf, '', refl_ws, 'CustomWorldNormal')
    print("CONNECTED_ANTITILE_TO_REFL_WS_OK")

m.set_editor_property('two_sided', False)
mel.recompile_material(m)
eal.save_asset(M_PATH, only_if_is_dirty=False)
print("MASTER_SAVED_OK | two_sided=", m.get_editor_property('two_sided'))
print("SHADER_STATS:", mel.get_statistics(m))
