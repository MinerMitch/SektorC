
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
for k,lb,i in [("schalt63","HISM_NWO_Prop_SM_Schaltkasten",63),("schnee209","HISM_NWO_SM_Schneewall_Bordstein_A",209),("schnee210","HISM_NWO_SM_Schneewall_Bordstein_A",210),
("zaun499","HISM_NWO_Zaun_Schmiedeeisen",499),("zaun500","HISM_NWO_Zaun_Schmiedeeisen",500),("pfl118","HISM_NWO_Pflanzkuebel",118),("hyd109","HISM_NWO_Prop_SM_Hydrant_Unterflur",109)]:
    c=comp(lb); t=c.get_instance_transform(i,True); b=c.static_mesh.get_bounds()
    top=t.transform_location(unreal.Vector(b.origin.x,b.origin.y,b.origin.z+b.box_extent.z)).z
    bot=t.transform_location(unreal.Vector(b.origin.x,b.origin.y,b.origin.z-b.box_extent.z)).z
    ctr=t.transform_location(b.origin)
    ign=[]; z0=top+5000; hits=[]
    for n in range(10):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(ctr.x,ctr.y,z0), unreal.Vector(ctr.x,ctr.y,bot-3000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        tt=h.to_tuple()
        if not tt[0]: break
        a=tt[9]; hits.append((a.get_actor_label() if a else "?", round(tt[4].z)))
        ign.append(a); z0=tt[4].z-0.5
    print(k, "top", round(top), "bot", round(bot), "col", c.get_collision_enabled(), "stack", hits)

