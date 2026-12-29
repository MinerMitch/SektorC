
import unreal
for p in ["/Game/SektorC/PhotoPass1_GE112/Materials/M_Chemnitz_Asphalt_Haupt","/Game/SektorC/Roads/CityRoadOverhaul_v1/Materials/M_CRO_Sidewalk_Platten_DE","/Game/SektorC/Roads/CityRoadOverhaul_v1/Materials/M_CRO_Embankment_Bankett_DE","/Game/SektorC/PhotoPass12_GE123/Materials/M_GE123_AAA_Grass_Master"]:
    m=unreal.EditorAssetLibrary.load_asset(p)
    exprs = unreal.MaterialEditingLibrary.get_material_expressions(m) if hasattr(unreal.MaterialEditingLibrary,'get_material_expressions') else []
    names=[e.get_class().get_name() for e in exprs]
    from collections import Counter
    print(p.split("/")[-1], Counter(names))
