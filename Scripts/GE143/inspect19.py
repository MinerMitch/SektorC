import unreal, math
from collections import defaultdict

sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)

parent = {}
def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra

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
print("components", len(comps))
rows = []
for root, ids in comps.items():
    xs = [pos[i][0] for i in ids]
    ys = [pos[i][1] for i in ids]
    zs = [pos[i][2] for i in ids]
    # distance to bridge
    cx = sum(xs)/len(xs); cy = sum(ys)/len(ys)
    d = min(math.hypot(pos[i][0]-27858, pos[i][1]+3227) for i in ids)
    rows.append((len(ids), round(d), round(min(xs)), round(max(xs)), round(min(ys)), round(max(ys)), round(min(zs),1), round(sorted(zs)[len(zs)//2],1), round(max(zs),1)))
rows.sort(key=lambda r: r[1])
for r in rows[:30]:
    print(r)
print("...")
print("largest", sorted(rows, key=lambda r: -r[0])[:8])
