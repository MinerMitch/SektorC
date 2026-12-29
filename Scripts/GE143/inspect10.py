import unreal, math
from collections import Counter

# bridge mesh vertices
bm = unreal.load_asset("/Game/SektorC/Props/GTA_World/Bridges/SM_Chemnitz_Bruecke_Fussgaenger")
md = bm.get_static_mesh_description(0)
print("bridge verts", md.get_vertex_count(), "groups", md.get_polygon_group_count())
zs = Counter()
pts = []
for i in range(md.get_vertex_count()):
    v = unreal.VertexID(i)
    if not md.is_vertex_valid(v):
        continue
    p = md.get_vertex_position(v)
    pts.append((p.x, p.y, p.z))
    zs[int(round(p.z))] += 1
print("bridge z hist", sorted(zs.items()))
# deck candidates: look at z around top of walking surface. bounds z -335..109
# sample vertices near centerline y~0
deck = [p for p in pts if abs(p[1]) < 80]
print("near center y count", len(deck))
print("center z", sorted(Counter(int(round(p[2])) for p in deck).items()))

# river group 1: classify horizontal water vs walls by polygon normal
sm = unreal.load_asset("/Game/SektorC/Environment/SM_Karte_v5_Wasser")
wmd = sm.get_static_mesh_description(0)
polys = wmd.get_polygon_group_polygons(unreal.PolygonGroupID(1))
horiz = []
vert = []
for p in polys:
    vs = wmd.get_polygon_vertices(p)
    pts3 = [wmd.get_vertex_position(v) for v in vs]
    if len(pts3) < 3:
        continue
    ax, ay, az = pts3[0].x, pts3[0].y, pts3[0].z
    bx, by, bz = pts3[1].x, pts3[1].y, pts3[1].z
    cx, cy, cz = pts3[2].x, pts3[2].y, pts3[2].z
    ux, uy, uz = bx-ax, by-ay, bz-az
    vx, vy, vz = cx-ax, cy-ay, cz-az
    nx = uy*vz - uz*vy
    ny = uz*vx - ux*vz
    nz = ux*vy - uy*vx
    nl = math.sqrt(nx*nx+ny*ny+nz*nz) or 1
    nz /= nl
    cxm = sum(q.x for q in pts3)/len(pts3)
    cym = sum(q.y for q in pts3)/len(pts3)
    czm = sum(q.z for q in pts3)/len(pts3)
    if abs(nz) > 0.7:
        horiz.append((cxm, cym, czm))
    else:
        vert.append((cxm, cym, czm))
print("horiz", len(horiz), "vert", len(vert))
print("horiz z", sorted(Counter(int(round(p[2]/10)*10) for p in horiz).items()))
print("vert z", sorted(Counter(int(round(p[2]/10)*10) for p in vert).items())[:30])

# horiz near pedestrian bridge
near = [p for p in horiz if math.hypot(p[0]-27858, p[1]+3227) < 4000]
print("horiz near bridge", len(near), "z", round(min(p[2] for p in near),1) if near else None, round(sorted(p[2] for p in near)[len(near)//2],1) if near else None, round(max(p[2] for p in near),1) if near else None)

# sample horiz along river: bin by position
# print spatial extent of horiz
if horiz:
    print("horiz extent x", round(min(p[0] for p in horiz)), round(max(p[0] for p in horiz)), "y", round(min(p[1] for p in horiz)), round(max(p[1] for p in horiz)))

# group 0 horiz?
polys0 = wmd.get_polygon_group_polygons(unreal.PolygonGroupID(0))
h0 = []
for p in polys0:
    vs = wmd.get_polygon_vertices(p)
    pts3 = [wmd.get_vertex_position(v) for v in vs]
    if len(pts3) < 3: continue
    h0.append((sum(q.x for q in pts3)/len(pts3), sum(q.y for q in pts3)/len(pts3), sum(q.z for q in pts3)/len(pts3)))
print("g0 polys", len(h0), "z", sorted(Counter(int(round(p[2])) for p in h0).items()))
near0 = [p for p in h0 if math.hypot(p[0]-27858, p[1]+3227) < 5000]
print("g0 near bridge", [(round(p[0]), round(p[1]), round(p[2],1)) for p in near0])
