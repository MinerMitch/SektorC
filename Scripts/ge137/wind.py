import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
mel = unreal.MaterialEditingLibrary
try:
    m = unreal.load_asset("/ProceduralVegetationEditor/SampleAssets/Materials/MasterMaterials/MA_Foliage_Trees")
    for label, fn in [("S", mel.get_scalar_parameter_names), ("SW", mel.get_static_switch_parameter_names), ("V", mel.get_vector_parameter_names)]:
        names = [str(n) for n in fn(m)]
        P(label, len(names))
        for n in names:
            if any(k in n.lower() for k in ["wind", "anim", "stiff"]):
                P("  ", n)
    P("funcs", [x for x in dir(mel) if "param" in x.lower()])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\wind.txt","w",encoding="utf-8").write("\n".join(OUT))
