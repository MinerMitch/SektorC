import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
try:
    m = unreal.load_asset("/ProceduralVegetationEditor/SampleAssets/Materials/MasterMaterials/MA_Foliage_Trees")
    P("S", [str(n) for n in mel.get_scalar_parameter_names(m)])
    P("SW", [str(n) for n in mel.get_static_switch_parameter_names(m)])
    P("V", [str(n) for n in mel.get_vector_parameter_names(m)])
    # material functions referenced
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    deps = ar.get_dependencies("/ProceduralVegetationEditor/SampleAssets/Materials/MasterMaterials/MA_Foliage_Trees", unreal.AssetRegistryDependencyOptions())
    P("DEPS")
    for d in deps or []:
        P("  ", str(d))
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\wind2.txt","w",encoding="utf-8").write("\n".join(OUT))
