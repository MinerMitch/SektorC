import unreal, math
from collections import Counter

sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)
verts = {}
for p in wmd.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    for v in wmd.get_polygon_vertices(p):
        if v.id_value in verts: continue
        q = wmd.get_vertex_position(v)
        verts[v.id_value] = (q.x, q.y, q.z)

yaw = math.radians(75.37)
px = (-math.sin(yaw), math.cos(yaw))
ax = (math.cos(yaw), math.sin(yaw))

# high verts of group 1 near the chemnitz corridor
high = []
for x,y,z in verts.values():
    dx, dy = x-27858, y+3227
    along = dx*px[0] + dy*px[1]
    across = dx*ax[0] + dy*ax[1]
    if -14000 < along < 2000 and abs(across) < 3000 and z > 180:
        high.append((round(along), round(across), round(x), round(y), round(z,1)))
print("high river verts near corridor", len(high))
for h in sorted(high)[:80]:
    print(" ", h)

# z distribution of all group1 in corridor
corr = []
for x,y,z in verts.values():
    dx, dy = x-27858, y+3227
    along = dx*px[0] + dy*px[1]
    across = dx*ax[0] + dy*ax[1]
    if -14000 < along < 2000 and abs(across) < 2500:
        corr.append(z)
print("corridor verts", len(corr), "zhist", sorted(Counter(int(round(z/20)*20) for z in corr).items()))

# global group1 connected? count verts z>250
print("g1 z>250", sum(1 for v in verts.values() if v[2] > 250), "z>200", sum(1 for v in verts.values() if v[2] > 200))
