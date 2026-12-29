import unreal, math
from collections import defaultdict, deque

eal = unreal.EditorAssetLibrary
smes = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

SRC = '/Game/SektorC/Environment/SM_Karte_v5_Wasser'
DST = '/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143'

src_sm = unreal.load_asset(SRC)
dst_sm = unreal.load_asset(DST)
src_md = src_sm.get_static_mesh_description(0)
dst_md = dst_sm.get_static_mesh_description(0)

# Collect Slot 1 vertices & topology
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
        k = (v, v2) if str(v) < str(v2) else (v2, v)
        edge_count[k] += 1

# Find Chemnitz component near the bridge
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
bins_z = defaultdict(list)
bins_xy = defaultdict(list)
for v in chemnitz_comp:
    x, y, z = vert_pos[v]
    b = int(math.floor(x / BIN_W))
    bins_z[b].append(z)
    bins_xy[b].append((x, y))

bin_z = {b: sorted(zs)[int(0.20 * (len(zs) - 1))] for b, zs in bins_z.items()}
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

# Identify boundary vertices of Chemnitz component
boundary_verts = set()
for (u, w), cnt in edge_count.items():
    if cnt == 1 and u in comp_set and w in comp_set:
        boundary_verts.add(u)
        boundary_verts.add(w)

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

# For each boundary vertex, compute outward normal directly from the boundary polygon edges (pointing away from river center!)
# Using local neighbor centroid of ALL vertices within 600cm in chemnitz_comp gives exact river centerline!
comp_pts = [(v, vert_pos[v][0], vert_pos[v][1]) for v in chemnitz_comp]

new_pos = {}
extended_count = 0
bridge_shifts = []
for v in chemnitz_comp:
    x, y, _ = vert_pos[v]
    nz = interp_z(x)
    nx, ny = x, y
    if v in boundary_verts:
        # Local river center from nearby vertices (within 700cm)
        near = [(px, py) for (pv, px, py) in comp_pts if (px - x)**2 + (py - y)**2 < 700.0**2]
        if near:
            cx = sum(p[0] for p in near) / len(near)
            cy = sum(p[1] for p in near) / len(near)
            dx, dy = x - cx, y - cy
            L = math.hypot(dx, dy)
            if L > 5.0:
                ux, uy = dx / L, dy / L
                # Check if current position is ALREADY inside terrain (lz >= nz + 20)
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
                        target_shift = 240.0
                    target_shift = min(target_shift, 520.0)
                if target_shift > 0.0:
                    nx = x + ux * target_shift
                    ny = y + uy * target_shift
                    extended_count += 1
                    if 27600 <= x <= 28600 and -3900 <= y <= -2900:
                        bridge_shifts.append((round(x), round(y), round(nx), round(ny), round(nz, 1), round(target_shift)))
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
print(f"RIVER_BANK_FIT_OK: boundary={len(boundary_verts)}, extended={extended_count}, bridge_shifts={len(bridge_shifts)}")
for s in bridge_shifts[:12]:
    print("  BRIDGE_SHIFT:", s)
