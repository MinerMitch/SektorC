import unreal, math
from collections import Counter
sm = unreal.load_asset("/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143")
wmd = sm.get_static_mesh_description(0)
yaw = math.radians(75.37)
px = (-math.sin(yaw), math.cos(yaw))
ax = (math.cos(yaw), math.sin(yaw))
verts = {}
for p in wmd.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    for v in wmd.get_polygon_vertices(p):
        if v.id_value in verts: continue
        q = wmd.get_vertex_position(v)
        verts[v.id_value] = (q.x, q.y, q.z)

for target in range(-12000, 1500, 1000):
    sel = []
    for x,y,z in verts.values():
        dx, dy = x-27858, y+3227
        along = dx*px[0] + dy*px[1]
        across = dx*ax[0] + dy*ax[1]
        if abs(along-target) < 300 and abs(across) < 500:
            sel.append(z)
    if sel:
        sel.sort()
        print("RS", target, "n", len(sel), "z", round(sel[0],1), round(sel[len(sel)//2],1), round(sel[-1],1))
    else:
        print("RS", target, "none")

# materials two sided?
for p in ["/Game/SektorC/FabWater_GE141/MI_FabWater_Lake_Schlossteich", "/Game/SektorC/FabWater_GE141/MI_FabWater_River_Chemnitz"]:
    mi = unreal.load_asset(p)
    base = mi
    try:
        print(p, "two_sided", mi.get_editor_property("two_sided") if hasattr(mi, "get_editor_property") else "?")
    except Exception as e:
        print("ts err", e)
    try:
        parent = mi.get_editor_property("parent")
        print(" parent", parent.get_path_name(), "two_sided", parent.get_editor_property("two_sided"))
    except Exception as e:
        print(" parent err", e)
