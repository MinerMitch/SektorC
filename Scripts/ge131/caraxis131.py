
import unreal, math
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
for lb in ["HISM_NWO_Auto_Limousine_Rot","HISM_NWO_Auto_Limousine_Grau","HISM_NWO_Auto_Kombi_Gruen"]:
    c=comp(lb); b=c.static_mesh.get_bounds()
    print(lb, c.static_mesh.get_path_name(), "ext", round(b.box_extent.x), round(b.box_extent.y), round(b.box_extent.z), "org", round(b.origin.x), round(b.origin.y))
    for i in range(min(c.get_instance_count(),60)):
        t=c.get_instance_transform(i,True); L=t.translation
        print("   ", i, round(L.x), round(L.y), "yaw", round(t.rotation.rotator().yaw), "mats", sorted(mats(L.x,L.y)))

