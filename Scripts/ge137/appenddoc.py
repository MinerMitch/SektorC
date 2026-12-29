import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    P(unreal.GeometryScript_MeshEdits.append_mesh_transformed.__doc__)
    P("---")
    P(unreal.GeometryScript_MeshEdits.append_mesh_transformed_with_materials.__doc__)
    P("---")
    P(unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh.__doc__[:800])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\appenddoc.txt","w",encoding="utf-8").write("\n".join(OUT))
