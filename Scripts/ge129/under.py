
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
L=json.load(open("D:/SektorC/Scripts/ge129/lanes_pts.json"))
for name in ("B95_A72_out","B95_A72_in"):
    for p in L[name]:
        if 4900 <= p[3] <= 5030 and p[2] > 2400:
            hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(p[0],p[1],p[2]-150), unreal.Vector(p[0],p[1],p[2]-1500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
            out=[]
            for h in hits or []:
                t=h.to_tuple(); m=t[10].get_material(0)
                out.append((round(t[5].z), t[9].get_actor_label(), m.get_name() if m else None))
            print(name, round(p[3]), round(p[2]), out)
