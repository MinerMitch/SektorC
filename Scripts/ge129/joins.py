
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
def stack(x,y):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,15000), unreal.Vector(x,y,-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple()
        comp=t[10]; actor=t[9]
        m=comp.get_material(0)
        out.append((round(t[5].z), actor.get_actor_label() if actor else None, m.get_name() if m else None))
    return out
R=json.load(open("D:/SektorC/Scripts/ge129/route.json"))
P=R["R"]
for a,b in ((348,354),(619,628)):
    pa=P[a]; pb=P[b]
    n=14
    for k in range(n+1):
        t=k/n
        x=pa[0]+(pb[0]-pa[0])*t; y=pa[1]+(pb[1]-pa[1])*t
        print(a,k, round(x), round(y), stack(x,y)[:5])
