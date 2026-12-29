import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
cars = [a for a in eas.get_all_level_actors() if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37")]
lanes = [a.get_component_by_class(unreal.SplineComponent) for a in eas.get_all_level_actors() if isinstance(a, unreal.SektorCTrafficLane)]
def lane_dist(x, y):
    return min(math.hypot(*(lambda p: (p.x-x, p.y-y))(sp.find_location_closest_to_world_location(unreal.Vector(x, y, 1900), unreal.SplineCoordinateSpace.WORLD))) for sp in lanes)
def hits(x, y):
    hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, cars, unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hs or []:
        t = h.to_tuple(); out.append((round(t[4].z), (t[9].get_actor_label() if t[9] else "?")[:24]))
    return out
yaw = math.radians(141.0)
# parking row line through car_13 extended both ways
x0, y0 = -16642.0, -5425.0
dx, dy = -652.0, 520.0
n = math.hypot(dx, dy); dx /= n; dy /= n
for k in range(-12, 30):
    s = k * 150
    x = x0 + dx * s; y = y0 + dy * s
    fp = []
    for f, t in [(0,0),(280,0),(-280,0),(0,110),(0,-110)]:
        px = x + f*math.cos(yaw) - t*math.sin(yaw)
        py_ = y + f*math.sin(yaw) + t*math.cos(yaw)
        h = hits(px, py_)
        fp.append(h[0] if h else None)
    print(k, round(x), round(y), "lane", round(lane_dist(x, y)), fp)
