import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
path_actor = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SM_Strassen_Fahrbahn_v6":
        path_actor = a
sm = path_actor.static_mesh_component.static_mesh
md = sm.get_static_mesh_description(0)

# polygon groups
for gi in range(md.get_polygon_group_count()):
    pg = unreal.PolygonGroupID(gi)
    print("PG", gi, "polys", md.get_num_polygon_group_polygons(pg))

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

# collect park path group? check which group is near bridge by sampling polygons
# We'll collect vertices of polygons whose centroid is near bridge, grouped by polygon group
from collections import defaultdict
groups = defaultdict(list)
for gi in range(md.get_polygon_group_count()):
    for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(gi)):
        pts = [md.get_vertex_position(v) for v in md.get_polygon_vertices(p)]
        if not pts: continue
        cx = sum(q.x for q in pts)/len(pts)
        cy = sum(q.y for q in pts)/len(pts)
        if math.hypot(cx-27858, cy+3227) < 1400:
            cz = sum(q.z for q in pts)/len(pts)
            dx, dy = cx-27858, cy+3227
            along = dx*ax[0] + dy*ax[1]
            across = dx*px[0] + dy*px[1]
            groups[gi].append((round(along), round(across), round(cz,1), round(cx), round(cy)))

for gi, rows in groups.items():
    print("GROUP", gi, "near", len(rows), "z", round(min(r[2] for r in rows),1), round(max(r[2] for r in rows),1))

# print park group polygons sorted by along
for gi, rows in groups.items():
    if len(rows) > 200:
        continue
    print("--- gi", gi)
    for r in sorted(rows):
        print(r)
