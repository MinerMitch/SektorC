import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    sm = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/Branch_Norway_Spruce_01")
    res = unreal.GeometryScript_AssetUtils.get_section_material_list_from_static_mesh(sm, unreal.GeometryScriptMeshReadLOD())
    P("len", len(res))
    for i, x in enumerate(res):
        try:
            P(i, [m.get_name() if m else None for m in x])
        except Exception:
            P(i, x)
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\sec.txt","w",encoding="utf-8").write("\n".join(OUT))
