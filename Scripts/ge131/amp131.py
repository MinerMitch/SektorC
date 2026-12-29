
import unreal
exec(open("D:/SektorC/Scripts/ge131/apply131c.py").read().split("props=[")[0])
for lb in ["HISM_NWO_Ampel_Ampel_Standard_Mast_PhaseB","HISM_NWO_Ampel_Ampel_Ausleger_Hauptstrasse_PhaseA"]:
    c=comp(lb); b=c.static_mesh.get_bounds()
    print(lb, c.static_mesh.get_path_name(), "org", b.origin, "ext", b.box_extent)
    for i in range(c.get_instance_count()):
        t=c.get_instance_transform(i,True); L=t.translation
        if (L.x+107900)**2+(L.y+56600)**2 < 2500**2:
            top=t.transform_location(unreal.Vector(b.origin.x,b.origin.y,b.origin.z+b.box_extent.z)).z
            print("  ", i, round(L.x), round(L.y), round(L.z), "top", round(top), t.scale3d)

