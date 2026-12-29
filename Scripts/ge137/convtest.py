import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    dm = unreal.DynamicMesh()
    P("dm", dm)
    sk = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Tree_Norway_Spruce_01/Tree_Norway_Spruce_01_A")
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    lod = unreal.GeometryScriptMeshReadLOD()
    res = unreal.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(sk, dm, opts, lod)
    P("copy", res)
    P("tris", dm.get_triangle_count())
    P("mats", unreal.GeometryScript_AssetUtils.get_material_list_from_skeletal_mesh(sk))
    P("lods", [m for m in dir(sk) if "lod" in m.lower()])
    copts = unreal.GeometryScriptCreateNewStaticMeshAssetOptions()
    P("create opts", [p for p in ["enable_nanite","nanite_settings","enable_collision","collision_mode","enable_recompute_normals","enable_recompute_tangents"] ])
    P(copts)
    topts = unreal.GeometryScriptCopyMeshToAssetOptions()
    P(topts)
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\convtest.txt","w",encoding="utf-8").write("\n".join(OUT))
