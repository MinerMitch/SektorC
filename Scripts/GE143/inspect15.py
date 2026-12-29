import unreal, math
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)
verts = {}
for gi in range(2):
  for p in wmd.get_polygon_group_polygons(unreal.PolygonGroupID(gi)):
    for v in wmd.get_polygon_vertices(p):
        q = wmd.get_vertex_position(v)
        verts[(gi, v.id_value)] = (gi, q.x, q.y, q.z)

yaw = math.radians(75.37)
px = (-math.sin(yaw), math.cos(yaw))
ax = (math.cos(yaw), math.sin(yaw))

for target in (0, -4500, -8000):
    print("=== RS", target, "===")
    rows = []
    for gi,x,y,z in verts.values():
        dx, dy = x-27858, y+3227
        along = dx*px[0] + dy*px[1]
        across = dx*ax[0] + dy*ax[1]
        if abs(along-target) < 180 and abs(across) < 2200:
            rows.append((round(across), gi, round(z,1), round(x), round(y)))
    for r in sorted(rows):
        print(r)
