import unreal, math
from collections import defaultdict, Counter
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
# chemnitz = component closest to bridge
best = None
for root, ids in comps.items():
    d = min(math.hypot(pos[i][0]-27858, pos[i][1]+3227) for i in ids)
    if best is None or d < best[0]:
        best = (d, ids)
ids = best[1]
print("chemnitz verts", len(ids))
zs = sorted(pos[i][2] for i in ids)
print("z", round(zs[0],1), round(zs[len(zs)//2],1), round(zs[-1],1))
print("zhist", sorted(Counter(int(round(pos[i][2]/10)*10) for i in ids).items()))
high = [pos[i] for i in ids if pos[i][2] > 180]
print("high >180", len(high))
for p in sorted(high, key=lambda t: -t[2])[:30]:
    print(" ", round(p[0]), round(p[1]), round(p[2],1))

# check shared vertices between groups?
g0 = set()
for p in wmd.get_polygon_group_polygons(unreal.PolygonGroupID(0)):
    for v in wmd.get_polygon_vertices(p):
        g0.add(v.id_value)
shared = [i for i in ids if i in g0]
print("shared with group0", len(shared))
