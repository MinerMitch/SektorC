
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def stack(x,y):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        break
    for h in h or []:
        t=h.to_tuple()
        a=t[9]; mat=""
        try:
            c=t[10]
            if c:
                mi=t[7] if len(t)>7 else -1
                m=c.get_material(0); mat=m.get_name() if m else "None"
        except Exception as e: mat=str(e)
        out.append((round(t[4].z,1), (a.get_actor_label() if a else "?")[:24], mat[:26]))
    return out
# scan across road near viewport
for y in [-89500, -88500, -87500]:
    for x in range(-160000, -149000, 400):
        s=stack(x,y)
        if s and not s[0][1].startswith("SM_Gel"):
            print(x, y, s[:3])
