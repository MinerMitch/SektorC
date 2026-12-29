import unreal, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()

def trace(x, y, ztop=8000.0, zbot=2000.0):
    hit = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,ztop), unreal.Vector(x,y,zbot), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [], unreal.DrawDebugTrace.NONE, True)
    # hit is HitResult? In UE python line_trace_single returns (bool, HitResult) sometimes
    return hit

# discover return
h = trace(-942108.2, 167468.2)
print("TRACE_TYPE", type(h), h)

gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
print("FWD", fx, fy, "RIGHT", rx, ry)

def describe(hit):
    if isinstance(hit, tuple):
        ok = hit[0]
        hr = hit[1] if len(hit) > 1 else None
    else:
        hr = hit
        ok = hit is not None
    if not ok or hr is None:
        return "MISS"
    try:
        actor = hr.get_editor_property("hit_actor")
    except Exception:
        actor = None
    try:
        loc = hr.get_editor_property("impact_point")
    except Exception:
        loc = None
    try:
        comp = hr.get_editor_property("hit_component")
    except Exception:
        comp = None
    an = actor.get_actor_label() if actor else "?"
    z = loc.z if loc else -1
    mat = ""
    try:
        face = hr.get_editor_property("face_index")
    except Exception:
        face = -1
    return "%s z=%.1f" % (an, z)

# sample along track and across
for s in range(-80, 81, 10):
    row = []
    for t in range(-20, 21, 4):
        x = gx + fx*s*100 + rx*t*100
        y = gy + fy*s*100 + ry*t*100
        row.append("%+d:%s" % (t, describe(trace(x,y))))
    print("S%+d | %s" % (s, " ; ".join(row)))
