import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    P(unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh.__doc__)
    P("----")
    P(unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh.__doc__)
    P("----")
    P(unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh.__doc__)
    P("----")
    P([m for m in dir(unreal) if m.startswith("DynamicMesh") and "Pool" in m])
    P(unreal.GeometryScriptCopyMeshFromAssetOptions.__doc__)
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\sig.txt","w",encoding="utf-8").write("\n".join(OUT))
