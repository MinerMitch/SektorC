import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
lanes = []; cars = []
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SektorCTrafficLane):
        lanes.append(a.get_component_by_class(unreal.SplineComponent))
    if a.get_actor_label() in ("BP_Auto_Salzstrasse37", "BP_SektorC_Offroad_Salzstrasse37"):
        cars.append(a)
def lane_dist(x, y):
    return min(math.hypot(*(lambda p: (p.x-x, p.y-y))(sp.find_location_closest_to_world_location(unreal.Vector(x, y, 1900), unreal.SplineCoordinateSpace.WORLD))) for sp in lanes)
def hits(x, y):
    hs = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x, y, 5000), unreal.Vector(x, y, -2000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, cars, unreal.DrawDebugTrace.NONE, True)
    out = []
    for h in hs or []:
        t = h.to_tuple(); out.append((round(t[4].z), t[9].get_actor_label() if t[9] else "?"))
    return out
yaw = math.radians(141.0)
for (x, y) in [(-16642, -5425), (-17294, -4905), (-16700, -7500), (-16200, -7700), (-17000, -8100), (-16900, -8000), (-16800, -7800), (-18200, -6700), (-18100, -6600), (-15200, -6900)]:
    print("==", x, y, "lane", round(lane_dist(x, y)))
    for f, s in [(0,0),(260,0),(-260,0),(0,110),(0,-110),(260,110),(-260,-110),(260,-110),(-260,110)]:
        px = x + f*math.cos(yaw) - s*math.sin(yaw)
        py_ = y + f*math.sin(yaw) + s*math.cos(yaw)
        print("   ", f, s, hits(px, py_)[:3], "lane", round(lane_dist(px, py_)))
