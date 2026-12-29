
import unreal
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
for y in range(-98000, -67999, 1000):
    line=[]
    for x in range(-190000, -119999, 1000):
        st=stack(x,y)
        labs=[s[1] for s in st]
        road=[l for l in labs if l.startswith(("CRO","GE118","SM_Str","SM_NWO","GE117"))]
        if labs and labs[0].startswith("SM_Geb"): c="B"
        elif road and labs[0].startswith("SM_Gel"): c="g"
        elif labs and labs[0].startswith("GE118"): c="R"
        elif labs and labs[0].startswith("CRO"): c="C"
        elif road: c="s"
        elif labs and labs[0].startswith("HISM"): c="T"
        else: c="."
        line.append(c)
    print(y, "".join(line))
print("x -190000..-120000 step 1000")
