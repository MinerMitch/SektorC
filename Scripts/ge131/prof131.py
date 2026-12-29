
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/ismscan.py").read().split("res={}")[0])
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
targets=[("HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA",36),("HISM_NWO_Schild_Schild_306_Vorfahrtsstrasse",55),("HISM_NWO_Schild_Schild_314_Parken",11),
("HISM_NWO_Schild_Schild_350_Fussgaengerueberweg",8),("HISM_NWO_Verteilerkasten",87),("HISM_NWO_Infotafel",5),("HISM_NWO_Pflanzkuebel",103),("HISM_NWO_Pflanzkuebel",154),
("HISM_GE123_P13_Dress_Laternen",39),("HISM_NWO_Auto_Limousine_Rot",1),("HISM_NWO_Auto_Limousine_Grau",5),("HISM_NWO_Auto_Limousine_Grau",19),("HISM_NWO_Auto_Kombi_Gruen",7),
("HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB",9)]
def mats(x,y):
    return sorted(set(q[1] for q in rib(x,y)))
for lb,i in targets:
    c=acts[lb].get_component_by_class(unreal.InstancedStaticMeshComponent)
    t=c.get_instance_transform(i, True); b=c.static_mesh.get_bounds(); L=t.translation
    r=t.rotation.rotator()
    print("==", lb, i, "piv", round(L.x), round(L.y), round(L.z), "rot", round(r.pitch), round(r.yaw), round(r.roll), "scale", round(t.scale3d.x,2), round(t.scale3d.y,2), round(t.scale3d.z,2), "bounds org", round(b.origin.x), round(b.origin.y), round(b.origin.z), "ext", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z), "col", c.get_collision_enabled())
    # radial profile: for 16 directions, distance to first non-asphalt and first outside ribbon
    for k in range(16):
        ang=k*math.pi/8
        dx,dy=math.cos(ang),math.sin(ang)
        seq=[]
        for d in range(0,2201,100):
            mm=mats(L.x+dx*d, L.y+dy*d)
            seq.append("." if not mm else "".join(str(q) for q in mm))
        print("   dir", round(math.degrees(ang)), " ".join(seq))

