
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
c=comp("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg")
for i in (44,45,8):
    t=c.get_instance_transform(i,True)
    print(i, t.scale3d, t.translation.z)
    L=t.translation
    ign=[]; z0=L.z+3000; hits=[]
    for n in range(8):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(L.x,L.y,z0), unreal.Vector(L.x,L.y,L.z-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        tt=h.to_tuple()
        if not tt[0]: break
        a=tt[9]; hits.append((a.get_actor_label() if a else "?", round(tt[4].z)))
        ign.append(a); z0=tt[4].z-0.5
    print("  stack", hits)

