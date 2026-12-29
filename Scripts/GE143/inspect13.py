import unreal, math
from collections import Counter, defaultdict

sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)
polys = wmd.get_polygon_group_polygons(unreal.PolygonGroupID(1))
horiz = []
for p in polys:
    pts3 = [wmd.get_vertex_position(v) for v in wmd.get_polygon_vertices(p)]
    if len(pts3) < 3: continue
    a, b, c = pts3[0], pts3[1], pts3[2]
    ux, uy, uz = b.x-a.x, b.y-a.y, b.z-a.z
    vx, vy, vz = c.x-a.x, c.y-a.y, c.z-a.z
    nx = uy*vz - uz*vy
    ny = uz*vx - ux*vz
    nz = ux*vy - uy*vx
    nl = math.sqrt(nx*nx+ny*ny+nz*nz) or 1
    if abs(nz/nl) < 0.7: continue
    horiz.append((sum(q.x for q in pts3)/len(pts3), sum(q.y for q in pts3)/len(pts3), sum(q.z for q in pts3)/len(pts3), nz/nl))

yaw = math.radians(75.37)
px = (-math.sin(yaw), math.cos(yaw))
ax = (math.cos(yaw), math.sin(yaw))

print("river surface bins along local river dir, within 2500 of axis")
for rs in range(-12000, 12001, 500):
    cx = 27858 + px[0]*rs
    cy = -3227 + px[1]*rs
    sel = []
    for x,y,z,nz in horiz:
        dx, dy = x-cx, y-cy
        along = dx*px[0] + dy*px[1]
        across = dx*ax[0] + dy*ax[1]
        if abs(along) < 250 and abs(across) < 1800:
            sel.append(z)
    if not sel:
        print("RS", rs, "none")
        continue
    sel.sort()
    print("RS", rs, "n", len(sel), "z", round(sel[0],1), round(sel[len(sel)//2],1), round(sel[-1],1), "p90", round(sel[int(len(sel)*0.9)],1))

# group 0 positions near river/lake connection
polys0 = wmd.get_polygon_group_polygons(unreal.PolygonGroupID(0))
g0 = []
seen = set()
for p in polys0:
    for v in wmd.get_polygon_vertices(p):
        if v.id_value in seen: continue
        seen.add(v.id_value)
        q = wmd.get_vertex_position(v)
        g0.append((q.x, q.y, q.z))
print("G0 verts", len(g0))
for q in sorted(g0, key=lambda t: math.hypot(t[0]-27858, t[1]+3227))[:15]:
    print(" g0", round(q[0]), round(q[1]), round(q[2],1), "dist", round(math.hypot(q[0]-27858, q[1]+3227)))
