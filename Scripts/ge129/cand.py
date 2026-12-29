import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
lanes = []; parked = []; cars = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SektorCTrafficLane):
        lanes.append(a.get_component_by_class(unreal.SplineComponent))
    lb = a.get_actor_label()
    if lb.startswith(("SM_Salz_GE111_Car", "GE124_Vehicle")):
        l = a.get_actor_location(); parked.append((l.x, l.y))
    if lb in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        cars.append(a)
def lane_dist(x, y):
    return min(math.hypot(*(lambda p: (p.x-x, p.y-y))(sp.find_location_closest_to_world_location(unreal.Vector(x, y, 1900), unreal.SplineCoordinateSpace.WORLD))) for sp in lanes)
def hits(x, y):
    hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, cars, unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hs or []:
        t = h.to_tuple(); out.append((round(t[4].z), t[9].get_actor_label() if t[9] else "?"))
    return out
ROAD = ("Salz", "Strassen", "Fahrbahn")
res = []
for x in range(-19500, -13500, 100):
    for y in range(-9500, -3500, 100):
        ld = lane_dist(x, y)
        if ld < 450: continue
        ok = True; zs = []; labs = set()
        for dx, dy in [(0,0),(250,0),(-250,0),(0,120),(0,-120),(250,120),(250,-120),(-250,120),(-250,-120),(150,60),(-150,-60)]:
            hh = hits(x+dx, y+dy)
            if not hh: ok = False; break
            z, lab = hh[0]
            if not any(k in lab for k in ROAD): ok = False; labs.add(lab); break
            zs.append(z)
            ldd = lane_dist(x+dx, y+dy)
            if ldd < 330: ok = False; break
        if not ok: continue
        if max(zs)-min(zs) > 30: continue
        pd = min(math.hypot(px-x, py-y) for px, py in parked)
        if pd < 600: continue
        res.append((x, y, zs[0], round(ld), round(pd)))
for r in res: print(r)
print(len(res))
