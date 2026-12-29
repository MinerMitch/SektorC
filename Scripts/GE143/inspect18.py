import unreal, math
from collections import defaultdict
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)
verts = {}
for gi in range(2):
    for p in wmd.get_polygon_group_polygons(unreal.PolygonGroupID(gi)):
        for v in wmd.get_polygon_vertices(p):
            if (gi, v.id_value) in verts: continue
            q = wmd.get_vertex_position(v)
            verts[(gi, v.id_value)] = (gi, q.x, q.y, q.z)

# grid clusters 200m
for gi in range(2):
    cells = defaultdict(list)
    for g,x,y,z in verts.values():
        if g != gi: continue
        cells[(int(x//20000), int(y//20000))].append(z)
    print("GROUP", gi, "cells", len(cells))
    for k, zs in sorted(cells.items(), key=lambda kv: -len(kv[1])):
        zs = sorted(zs)
        print(" ", k, "n", len(zs), "z", round(zs[0],1), round(zs[len(zs)//2],1), round(zs[-1],1))
