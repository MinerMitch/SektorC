import unreal, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = ues.get_editor_world()
osm = json.load(open("D:/SektorC/Scripts/ge132/osm_projected_ue.json"))

def find_actor(lbl):
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == lbl:
            return a
    return None

# 1. Check SM_A72_Ext_Road_00 south-most end (near Y=-148000) via line trace grid
print("=== SM_A72_Ext_Road_00 SOUTH END ===")
hits_a72 = []
for x in range(-520000, -485000, 1000):
    for y in range(-160000, -145000, 1000):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,20000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if h and h.to_tuple()[0] and h.to_tuple()[9] and h.to_tuple()[9].get_actor_label() == "SM_A72_Ext_Road_00":
            hits_a72.append((x, y, round(h.to_tuple()[4].z, 1)))
if hits_a72:
    max_y = max(p[1] for p in hits_a72)
    south_pts = [p for p in hits_a72 if p[1] >= max_y - 2000]
    cx = sum(p[0] for p in south_pts)/len(south_pts)
    cz = sum(p[2] for p in south_pts)/len(south_pts)
    north_pts = [p for p in hits_a72 if abs(p[1] - (max_y - 10000)) <= 1000]
    nx = sum(p[0] for p in north_pts)/len(north_pts) if north_pts else cx
    print(f"  South end: max_y={max_y}, center_x={cx:.0f}, z={cz:.1f}, width_x=[{min(p[0] for p in south_pts)}..{max(p[0] for p in south_pts)}], north_100m_x={nx:.0f}")

# 2. Check SM_A4_West_Road east-most end (near X=-542772) and West alignment vs OSM
print("=== SM_A4_West_Road EAST END & ALIGNMENT ===")
for x in [-543000, -545000, -560000, -600000, -650000, -700000]:
    # find OSM A4 y at this x
    ys_osm = []
    for rw in osm["A4"]:
        for i in range(len(rw["pts"])-1):
            ax,ay = rw["pts"][i]; bx,by = rw["pts"][i+1]
            if (ax <= x <= bx) or (bx <= x <= ax):
                t = (x - ax) / (bx - ax) if bx != ax else 0
                ys_osm.append(ay + (by - ay) * t)
    y_osm = sum(ys_osm)/len(ys_osm) if ys_osm else -95000
    # scan Y around y_osm +- 15000
    a4_ys = []
    for dy in range(-15000, 15001, 500):
        y = y_osm + dy
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,20000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if h and h.to_tuple()[0] and h.to_tuple()[9] and h.to_tuple()[9].get_actor_label() == "SM_A4_West_Road":
            a4_ys.append((y, round(h.to_tuple()[4].z, 1)))
    if a4_ys:
        cy = sum(p[0] for p in a4_ys)/len(a4_ys)
        cz = sum(p[1] for p in a4_ys)/len(a4_ys)
        print(f"  X={x}: OSM_Y={y_osm:.0f}, SM_A4_West_Road Y=[{min(p[0] for p in a4_ys):.0f}..{max(p[0] for p in a4_ys):.0f}] (dY={cy-y_osm:+.0f}cm), Z={cz:.1f}")
    else:
        print(f"  X={x}: OSM_Y={y_osm:.0f}, NO SM_A4_West_Road hit within +-150m!")

# 3. Check GE118_LeipzigerStr_Asphalt_Ribbon alignment vs OSM Leipziger Str
print("=== GE118_LeipzigerStr_Asphalt_Ribbon vs OSM ===")
for x in [-70000, -100000, -130000, -160000, -190000, -203000]:
    ys_osm = []
    for rw in osm["Leipziger"]:
        for i in range(len(rw["pts"])-1):
            ax,ay = rw["pts"][i]; bx,by = rw["pts"][i+1]
            if (ax <= x <= bx) or (bx <= x <= ax):
                t = (x - ax) / (bx - ax) if bx != ax else 0
                ys_osm.append(ay + (by - ay) * t)
    if not ys_osm: continue
    y_osm = sum(ys_osm)/len(ys_osm)
    hit_ys = []
    for dy in range(-5000, 5001, 250):
        y = y_osm + dy
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,20000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if h and h.to_tuple()[0] and h.to_tuple()[9] and h.to_tuple()[9].get_actor_label() == "GE118_LeipzigerStr_Asphalt_Ribbon":
            hit_ys.append((y, round(h.to_tuple()[4].z, 1)))
    if hit_ys:
        cy = sum(p[0] for p in hit_ys)/len(hit_ys)
        cz = sum(p[1] for p in hit_ys)/len(hit_ys)
        print(f"  X={x}: OSM_Y={y_osm:.0f}, GE118 Y=[{min(p[0] for p in hit_ys):.0f}..{max(p[0] for p in hit_ys):.0f}] (dY={cy-y_osm:+.0f}cm), Z={cz:.1f}")
    else:
        print(f"  X={x}: OSM_Y={y_osm:.0f}, NO GE118 hit within +-50m")

# 4. Check GE116 / GE117 prop X ranges
print("=== GE116/GE117 PROP RANGES ===")
by_p = {}
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl.startswith(("GE116_", "GE117_")):
        p = "_".join(lbl.split("_")[:3])
        loc = a.get_actor_location()
        by_p.setdefault(p, []).append((loc.x, loc.y, loc.z))
for k, pts in sorted(by_p.items()):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    print(f"  {k:32s} ({len(pts):2d}): X=[{min(xs):8.0f}..{max(xs):8.0f}] Y=[{min(ys):8.0f}..{max(ys):8.0f}]")
