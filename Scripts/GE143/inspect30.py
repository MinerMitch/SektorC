import unreal, math
from collections import defaultdict
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

def ground(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x,y,3000), unreal.Vector(x,y,-800), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if hits:
        for h in hits:
            d = h.to_dict()
            actor = d.get("hit_actor")
            lab = actor.get_actor_label() if actor else "?"
            if any(k in lab for k in ("Baum","Gras","Bush","WaterVolume")): continue
            out.append((lab, round(d["impact_point"].z,1)))
    return out

sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)
parent = {}
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a,b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[rb] = ra
pos = {}
for p in wmd.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    ids = []
    for v in wmd.get_polygon_vertices(p):
        vid = v.id_value
        if vid not in parent:
            parent[vid] = vid
            q = wmd.get_vertex_position(v)
            pos[vid] = (q.x, q.y, q.z)
        ids.append(vid)
    for i in range(1, len(ids)):
        union(ids[0], ids[i])
comps = defaultdict(list)
for vid in parent:
    comps[find(vid)].append(vid)
best = None
for root, ids in comps.items():
    d = min(math.hypot(pos[i][0]-27858, pos[i][1]+3227) for i in ids)
    if best is None or d < best[0]:
        best = (d, ids)
ids = best[1]
for dz in (150, 170, 180):
    pass
print("high verts vs ground")
for i in ids:
    x,y,z = pos[i]
    if z < 180: continue
    g = ground(x,y)
    gz = g[0][1] if g else None
    flag = ""
    if gz is not None and z + 165 > gz + 5:
        flag = "OVER"
    print(round(x), round(y), round(z,1), "ground", g[:2], "raised", round(z+165,1), flag)
