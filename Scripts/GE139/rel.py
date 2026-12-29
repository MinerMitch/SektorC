import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

def hits(x, y, ztop=4700.0, zbot=1500.0):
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

for a in eas.get_all_level_actors():
    if a is None: continue
    lab = a.get_actor_label()
    if lab.startswith("GE115_Sachsenring_") or lab in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","SC_PlayerStart_Salzstrasse37"):
        loc = a.get_actor_location()
        dx, dy = loc.x-gx, loc.y-gy
        s = (dx*fx + dy*fy)/100.0
        t = (dx*rx + dy*ry)/100.0
        print("REL|%s|s=%.1fm|t=%.1fm|z=%.1f|yaw=%.1f" % (lab, s, t, loc.z, a.get_actor_rotation().yaw))

# current cars ground offset
for lab in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37","SC_PlayerStart_Salzstrasse37"):
    for a in eas.get_all_level_actors():
        if a and a.get_actor_label()==lab:
            loc = a.get_actor_location()
            print("GROUND", lab, "actorz", round(loc.z,1), hits(loc.x, loc.y, loc.z+500, loc.z-2000))
            o,e = a.get_actor_bounds(False)
            print("  bounds origin", o, "ext", e)

# finer edges around start, s from -15 to 25, t -9 to 9 step 0.5
print("--- edges ---")
for s in [-20,-10,-5,0,5,10,15,20,25]:
    edges = []
    prev = None
    for i in range(-90, 91):
        t = i*0.1
        x = gx + fx*s*100 + rx*t*100
        y = gy + fy*s*100 + ry*t*100
        hs = hits(x,y,4600,2500)
        top = hs[0][0] if hs else "-"
        kind = "T" if "Strecke" in top else ("G" if "Terrain" in top else top[:12])
        if kind != prev:
            edges.append("%s@%.1f" % (kind, t))
            prev = kind
    print("S", s, edges)
