
import unreal, csv, math

world = unreal.EditorLevelLibrary.get_editor_world()
actors = unreal.EditorLevelLibrary.get_all_level_actors()

# Find water bounds, landmarks, player start, and key zones
for lbl in ["SM_Karte_v5_Wasser", "SM_Landmark_Schlossschule", "SM_Landmark_Netto", "SC_PlayerStart_Salzstrasse37", "SC_Cam_09_Schlossteich_Promenade", "SC_Schneefall_Winter_Schlossberg", "SC_Schneefall_Winter_Promenade"]:
    for a in actors:
        if a.get_actor_label() == lbl:
            loc = a.get_actor_location()
            o, e = a.get_actor_bounds(False)
            print(f"LOC {lbl}: pos=({loc.x:.0f},{loc.y:.0f},{loc.z:.0f}) bounds_center=({o.x:.0f},{o.y:.0f},{o.z:.0f}) ext=({e.x:.0f},{e.y:.0f},{e.z:.0f})")

# Sample Landscape height grid to find Schlossberg peak and Schlossteich water level
def trace_landscape(x, y):
    res = unreal.SystemLibrary.line_trace_single(
        world, unreal.Vector(x, y, 8000.0), unreal.Vector(x, y, -2000.0),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True
    )
    if res:
        t = res.to_tuple()
        if t[0]:
            return t[5].z, (t[9].get_actor_label() if t[9] else "")
    return None, ""

# Analyze CSV walls & fences spatial clusters
csv_path = r"D:\SektorC\Assets\04_Requisiten_v4\platzierung_ue5_koordinaten.csv"
ret_ways = {}
wall_ways = {}
fence_ways = {}
with open(csv_path, encoding="utf-8-sig") as f:
    for row in csv.DictReader(f, delimiter=";"):
        m = row["mesh"]
        ot = row["osm_typ"]
        wid = row["osm_id"]
        x = float(row["ue_x_cm"].replace(",", "."))
        y = float(row["ue_y_cm"].replace(",", "."))
        if ot == "barrier=retaining_wall":
            ret_ways.setdefault(wid, []).append((x, y))
        elif ot == "barrier=wall":
            wall_ways.setdefault(wid, []).append((x, y))
        elif ot == "barrier=fence":
            fence_ways.setdefault(wid, []).append((x, y))

print(f"\nRETAINING_WALL ways: {len(ret_ways)}, total segs: {sum(len(v) for v in ret_ways.values())}")
for wid, pts in sorted(ret_ways.items(), key=lambda kv: -len(kv[1]))[:12]:
    cx = sum(p[0] for p in pts)/len(pts)
    cy = sum(p[1] for p in pts)/len(pts)
    z, hit = trace_landscape(cx, cy)
    print(f"  {wid}: segs={len(pts)} center=({cx:.0f},{cy:.0f}) z={z:.0f if z else 0} hit={hit}")

print(f"\nWALL ways: {len(wall_ways)}, total segs: {sum(len(v) for v in wall_ways.values())}")
for wid, pts in sorted(wall_ways.items(), key=lambda kv: -len(kv[1]))[:10]:
    cx = sum(p[0] for p in pts)/len(pts)
    cy = sum(p[1] for p in pts)/len(pts)
    print(f"  {wid}: segs={len(pts)} center=({cx:.0f},{cy:.0f})")

print(f"\nFENCE ways: {len(fence_ways)}, total segs: {sum(len(v) for v in fence_ways.values())}")

