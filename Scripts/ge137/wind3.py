import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
def dump(path):
    a = unreal.load_asset(path)
    P("==", path, a.get_class().get_name() if a else None)
    if not a: return
    if isinstance(a, unreal.MaterialInstanceConstant):
        par = a.get_editor_property("parent")
        P(" parent", par.get_path_name() if par else None)
    try:
        for n in [str(x) for x in mel.get_scalar_parameter_names(a)]:
            if any(k in n.lower() for k in ["wind","anim","stiff"]):
                try:
                    v = mel.get_material_instance_scalar_parameter_value(a, n) if isinstance(a, unreal.MaterialInstanceConstant) else mel.get_material_default_scalar_parameter_value(a, n)
                except Exception as e:
                    v = "err " + str(e)
                P("  S", n, v)
    except Exception as e:
        P(" scalar err", e)
    try:
        for n in [str(x) for x in mel.get_static_switch_parameter_names(a)]:
            if "wind" in n.lower():
                P("  SW", n)
    except Exception as e:
        P(" sw err", e)
for p in [
 "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Bark_01",
 "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Foliage_01",
 "/Game/Megaplant_Library/Tree_Norway_Spruce/Materials/MI_Norway_Spruce_Decorations_01",
 "/Game/CommonHazel/Materials/SimpleWind/MI_EuropeanHazel_TwoSided",
 "/Game/CommonHazel/Materials/SimpleWind/MI_EuropeanHazel_Tileable",
 "/Game/SektorC/FabFoliage_GE135/MI_GE135_BlackAlder_Sapling_TwoSided",
 "/Game/BlackAlder/Materials/SimpleWind/MI_BlackAlder_Sapling_TwoSided",
]:
    dump(p)
# GE134 wind copies
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for folder in ["/Game/SektorC/TreeWindFix_GE134", "/Game/SektorC/FabFoliage_GE135"]:
    for x in ar.get_assets_by_path(folder, True):
        P("ASSET", str(x.package_name), str(x.asset_class_path.asset_name))
open(r"D:\SektorC\Scripts\ge137\wind3.txt","w",encoding="utf-8").write("\n".join(OUT))
