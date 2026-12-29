
import unreal, json, math
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?")))
        z0=t[4].z-1.5
    return out
osm = json.load(open(r"D:\SektorC\FixPass_GE117\osm_inner_centerline.json"))
salz = osm["salzstrasse"]; leip = osm["leipziger_strasse"]
pts=[tuple(p[:2]) for p in salz]+[tuple(p[:2]) for p in leip[1:]]
for i in [104,110,117,122,127,130,135,140,144]:
    print(i, [round(v) for v in pts[i]], stack(*pts[i])[:4])
# scan horizontally at y=-86573 from x=-175000 to -150000
for x in range(-175000, -149000, 1000):
    print(x, -86573, stack(x,-86573)[:3])
