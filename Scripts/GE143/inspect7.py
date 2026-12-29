import unreal, math, collections
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
md = sm.get_static_mesh_description(0)

spots = {
 "bridge": (27858.0, -3227.0),
 "stone": (32172.0, -4166.0),
 "lake": (13230.0, 13162.0),
}
for gi in range(2):
    pg = unreal.PolygonGroupID(gi)
    polys = md.get_polygon_group_polygons(pg)
    verts = {}
    for p in polys:
        for v in md.get_polygon_vertices(p):
            vid = v.id_value
            if vid in verts:
                continue
            pos = md.get_vertex_position(v)
            verts[vid] = (pos.x, pos.y, pos.z)
    print("GROUP", gi, "verts", len(verts))
    for name, (cx, cy) in spots.items():
        near = [p for p in verts.values() if math.hypot(p[0]-cx, p[1]-cy) < 2500]
        if not near:
            print(" ", name, "none within 2500")
            continue
        zs = sorted(p[2] for p in near)
        print(" ", name, "n", len(near), "z", round(zs[0],1), round(zs[len(zs)//2],1), round(zs[-1],1), "xy", round(min(p[0] for p in near)), round(max(p[0] for p in near)), round(min(p[1] for p in near)), round(max(p[1] for p in near)))

# group 0 z clusters with centroids
pg = unreal.PolygonGroupID(0)
polys = md.get_polygon_group_polygons(pg)
verts = {}
for p in polys:
    for v in md.get_polygon_vertices(p):
        pos = md.get_vertex_position(v)
        verts[v.id_value] = (pos.x, pos.y, pos.z)
clusters = collections.defaultdict(list)
for p in verts.values():
    clusters[int(round(p[2]/50.0)*50)].append(p)
for k in sorted(clusters):
    pts = clusters[k]
    print("G0 cluster z~", k, "n", len(pts), "cx", round(sum(p[0] for p in pts)/len(pts)), "cy", round(sum(p[1] for p in pts)/len(pts)), "xr", round(min(p[0] for p in pts)), round(max(p[0] for p in pts)), "yr", round(min(p[1] for p in pts)), round(max(p[1] for p in pts)))
