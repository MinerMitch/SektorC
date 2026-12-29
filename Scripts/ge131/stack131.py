
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
items=[("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",44),("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",8),
("HISM_NWO_Laterne_SM_Strassenlaterne",327),("HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9),
("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36),("HISM_NWO_Schild_Schild_306_Vorfahrtsstrasse",55),("HISM_NWO_Schild_Schild_314_Parken",11),
("HISM_NWO_Verteilerkasten",87),("HISM_NWO_Infotafel",5),("HISM_NWO_Pflanzkuebel",103),("HISM_NWO_Pflanzkuebel",154),("HISM_GE123_P13_Dress_Laternen",39),
("HISM_NWO_Auto_Limousine_Rot",1),("HISM_NWO_Auto_Limousine_Grau",5),("HISM_NWO_Auto_Limousine_Grau",19),("HISM_NWO_Auto_Kombi_Gruen",7)]
for lb,i in items:
    c=comp(lb); t=c.get_instance_transform(i,True); L=t.translation
    b=c.static_mesh.get_bounds()
    bottom=t.transform_location(unreal.Vector(b.origin.x,b.origin.y,b.origin.z-b.box_extent.z)).z
    ign=[]; z0=L.z+5000; hits=[]
    for n in range(10):
        h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(L.x,L.y,z0), unreal.Vector(L.x,L.y,L.z-5000), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        if h is None: break
        tt=h.to_tuple()
        if not tt[0]: break
        a=tt[9]; hits.append((a.get_actor_label() if a else "?", round(tt[4].z)))
        ign.append(a); z0=tt[4].z-0.5
    print(lb, i, "pivz", round(L.z), "bottom", round(bottom), "stack", hits)

