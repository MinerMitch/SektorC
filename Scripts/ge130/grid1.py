
import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world()
def stack(x,y, complex_=True):
    out=[]; z0=60000.0
    for _ in range(8):
        h = unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,-20000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, complex_, [], unreal.DrawDebugTrace.NONE, True)
        if not h: break
        t=h.to_tuple()
        if not t[0]: break
        a=t[9]; mat=""
        try:
            c=t[10]
            if c:
                m=c.get_material(0); mat=m.get_name() if m else "None"
        except Exception: pass
        out.append([round(t[4].z,1), (a.get_actor_label() if a else "?")[:30], mat[:28]])
        z0=t[4].z-1.5
    return out
rows=[]
for y in range(-90000, -77999, 500):
    line=[]
    for x in range(-153000, -139999, 500):
        st=stack(x,y)
        top = st[0][1][:6] if st else "-"
        code = {"SM_Gel":"..", "CRO_NW":"CC", "GE118_":"RR", "SM_Geb":"BB"}.get(top, top[:2])
        # detect road below top
        if st and st[0][1].startswith("SM_Gel") and any(s[1].startswith(("CRO","GE118","SM_Str")) for s in st[1:]): code="gg"
        line.append(code)
    rows.append((y, "".join(line)))
print("x from -153000 step 500")
for y,l in rows: print(y, l)
print(stack(-145817,-81743), stack(-145817,-81743, False))
