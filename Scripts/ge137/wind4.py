import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
for p in [
 "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01",
 "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01",
 "/ProceduralVegetationEditor/SampleAssets/Materials/MasterMaterials/MA_Foliage_Trees",
]:
    a = unreal.load_asset(p)
    P("==", p)
    try:
        P("S", [str(n) for n in mel.get_scalar_parameter_names(a)])
    except Exception as e:
        P("err", e)
    try:
        P("SW", [str(n) for n in mel.get_static_switch_parameter_names(a)])
    except Exception as e:
        P("err", e)
# wind values on GE134 trunk vs leaves
for p in [
 "/Game/SektorC/TreeWindFix_GE134/MI_GE134_BlackAlder_Trunk_01",
 "/Game/SektorC/TreeWindFix_GE134/MI_GE134_BlackAlder_TwoSided",
 "/Game/SektorC/TreeWindFix_GE134/MI_GE134_Hornbeam_Trunk_01",
 "/Game/SektorC/TreeWindFix_GE134/MI_GE134_Hornbeam_TwoSided",
]:
    a = unreal.load_asset(p)
    P("==", p)
    for n in ["Wind Animation Strength", "Wind Noise Strength", "Additional Wind Animation Noise Strength"]:
        try:
            P(" ", n, mel.get_material_instance_scalar_parameter_value(a, n))
        except Exception as e:
            P(" ", n, e)
open(r"D:\SektorC\Scripts\ge137\wind4.txt","w",encoding="utf-8").write("\n".join(OUT))
