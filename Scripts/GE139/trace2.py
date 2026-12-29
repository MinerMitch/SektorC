import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()

def hits(x, y, ztop=4700.0, zbot=2500.0):
    res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,ztop), unreal.Vector(x,y,zbot), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out = []
    if not res:
        return out
    for h in res:
        t = h.to_tuple()
        if not t[0]:
            continue
        a = t[9]
        lab = a.get_actor_label() if a else "?"
        out.append((lab, round(t[4].z,1)))
    return out

gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)

print("CENTER", hits(gx, gy, 8000, 2000))
print("SAFETY1", hits(-941701.9, 165421.9, 8000, 2000))

for s in range(-60, 121, 10):
    row = []
    for t in range(-16, 17, 2):
        x = gx + fx*s*100 + rx*t*100
        y = gy + fy*s*100 + ry*t*100
        hs = hits(x, y)
        if not hs:
            row.append("%+d:-" % t)
        else:
            # lowest? first is topmost
            labs = ",".join("%s@%.0f" % (lab.replace("SM_","").replace("GE115_",""), z) for lab,z in hs[:3])
            row.append("%+d:%s" % (t, labs))
    print("S%+d | %s" % (s, " ; ".join(row)))
