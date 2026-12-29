import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
lanes = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SektorCTrafficLane):
        sp = a.get_component_by_class(unreal.SplineComponent)
        lanes.append((a.get_actor_label(), sp))
cars = [a for a in eas.get_all_level_actors() if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37")]
ign = cars
def trace(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hits or []:
        t = h.to_tuple(); act = t[9]
        out.append((round(t[4].z), act.get_actor_label() if act else None))
    return out[:3]
def lane_dist(x, y):
    best = 1e9; bl = None
    for lab, sp in lanes:
        p = sp.find_location_closest_to_world_location(unreal.Vector(x, y, 1900), unreal.SplineCoordinateSpace.WORLD)
        d = math.hypot(p.x - x, p.y - y)
        if d < best: best = d; bl = lab
    return round(best), bl
# parked static cars on Salzstrasse
for a in eas.get_all_level_actors():
    lb = a.get_actor_label()
    if lb.startswith("SM_Salz_GE111_Car") or lb.startswith("GE124_Vehicle"):
        l = a.get_actor_location()
        print("PARKED", lb, round(l.x), round(l.y), round(l.z), "yaw", round(a.get_actor_rotation().yaw,1), "lanedist", lane_dist(l.x, l.y))
for lab in ["BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37", "SC_PlayerStart_Salzstrasse37"]:
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == lab:
            l = a.get_actor_location()
            print(lab, round(l.x), round(l.y), round(l.z), "lanedist", lane_dist(l.x, l.y), trace(l.x, l.y))
# grid around start
for x in range(-21000, -11000, 500):
    row = []
    for y in range(-11000, -3000, 500):
        t = trace(x, y)
        d, bl = lane_dist(x, y)
        top = t[0] if t else (None, None)
        row.append("%d/%s/%d" % (top[0] if top[0] is not None else -1, (top[1] or "-")[:10], d//100))
    print(x, " ".join(row))
