
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
for lb,idx in [("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",[44,8]),("HISM_NWO_Laterne_SM_Strassenlaterne",[327]),("HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",[9]),
 ("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",[36]),("HISM_NWO_Schild_Schild_306_Vorfahrtsstrasse",[55]),("HISM_NWO_Schild_Schild_314_Parken",[11]),
 ("HISM_NWO_Verteilerkasten",[87]),("HISM_NWO_Infotafel",[5]),("HISM_NWO_Pflanzkuebel",[103,154]),("HISM_GE123_P13_Dress_Laternen",[39]),
 ("HISM_NWO_Auto_Limousine_Rot",[1]),("HISM_NWO_Auto_Limousine_Grau",[5,19]),("HISM_NWO_Auto_Kombi_Gruen",[7])]:
    c=comp(lb)
    for i in idx:
        t=c.get_instance_transform(i,True); r=t.rotation.rotator(); L=t.translation
        print(lb, i, "loc", round(L.x), round(L.y), round(L.z), "rot p/y/r", round(r.pitch,1), round(r.yaw,1), round(r.roll,1))

