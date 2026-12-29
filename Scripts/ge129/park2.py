import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
lanes = []
parked = []
cars = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SektorCTrafficLane):
        lanes.append((a.get_actor_label(), a.get_component_by_class(unreal.SplineComponent)))
    lb = a.get_actor_label()
    if lb.startswith(("SM_Salz_GE111_Car", "GE124_Vehicle")):
        l = a.get_actor_location(); parked.append((lb, l.x, l.y))
    if lb in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        cars.append(a)
def trace(x, y):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, cars, unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hits or []:
        t = h.to_tuple(); act = t[9]
        out.append((round(t[4].z), (act.get_actor_label() if act else "?")[:22]))
    return out[:2]
def lane_dist(x, y):
    best = 1e9
    for lab, sp in lanes:
        p = sp.find_location_closest_to_world_location(unreal.Vector(x, y, 1900), unreal.SplineCoordinateSpace.WORLD)
        best = min(best, math.hypot(p.x - x, p.y - y))
    return round(best)
def park_dist(x, y):
    return round(min([math.hypot(px-x, py-y) for _, px, py in parked] or [9999]))
ys = list(range(-10000, -3500, 250))
print("cols y:", ys)
for x in range(-20000, -12500, 250):
    row = []
    for y in ys:
        t = trace(x, y)
        top = t[0] if t else (-1, "-")
        row.append("%d:%s:%d:%d" % (top[0], top[1][:6], lane_dist(x, y)//50, park_dist(x, y)//100))
    print(x, " ".join(row))
