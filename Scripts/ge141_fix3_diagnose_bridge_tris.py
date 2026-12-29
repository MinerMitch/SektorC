import unreal, math
from collections import defaultdict

dst = unreal.load_asset("/Game/SektorC/RiverBridgeFix_GE143/SM_Karte_v5_Wasser_GE143")
md = dst.get_static_mesh_description(0)

# Check ALL Slot 1 vertices near the bridge (27600..28800, -4000..-2800) regardless of component!
parent = {}
pos = {}
for p in md.get_polygon_group_polygons(unreal.PolygonGroupID(1)):
    ids = []
    for v in md.get_polygon_vertices(p):
        vid = v.id_value
        if vid not in parent:
            parent[vid] = vid
            pos[vid] = md.get_vertex_position(v)
        ids.append(vid)
    for i in range(1, len(ids)):
        ra, rb = ids[0], ids[i]
        while parent[ra] != ra: ra = parent[ra]
        while parent[rb] != rb: rb = parent[rb]
        if ra != rb: parent[rb] = ra

comps = defaultdict(list)
for vid in parent:
    r = vid
    while parent[r] != r: r = parent[r]
    comps[r].append(vid)

print(f"TOTAL_SLOT1_COMPS={len(comps)} | TOTAL_SLOT1_VERTS={len(pos)}")
for root, ids in sorted(comps.items(), key=lambda kv: -len(kv[1]))[:10]:
    near = [pos[i] for i in ids if 27600 <= pos[i].x <= 28800 and -4000 <= pos[i].y <= -2800]
    if near:
        zs = [q.z for q in near]
        print(f"  COMP root={root} total={len(ids)} near_bridge={len(near)} Zmin={min(zs):.1f} Zmax={max(zs):.1f}")

# Also check if there is ANY OTHER actor (e.g. terrain / road / bridge / another water mesh) right at the bright gray triangle (28200..28600, -3500..-3100)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
print("=== ALL ACTORS NEAR (28300, -3350) ===")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    bb_origin, bb_ext = a.get_actor_bounds(False)
    if abs(bb_origin.x - 28300) < bb_ext.x + 300 and abs(bb_origin.y + 3350) < bb_ext.y + 300:
        lbl = a.get_actor_label()
        if not any(k in lbl for k in ("Baum", "Gras", "Bush", "Busch", "Foliage", "Laterne")):
            print(f"  {lbl} ({a.get_class().get_name()}) origin=({bb_origin.x:.0f},{bb_origin.y:.0f},{bb_origin.z:.0f}) ext=({bb_ext.x:.0f},{bb_ext.y:.0f},{bb_ext.z:.0f})")
