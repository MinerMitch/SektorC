import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    lod = unreal.GeometryScriptMeshReadLOD()
    P(lod)
    P([x for x in dir(unreal) if "ReadLOD" in x or "LODType" in x])
    if hasattr(unreal, "GeometryScriptLODType"):
        P([x for x in dir(unreal.GeometryScriptLODType) if x[0] != "_"])
    sm = unreal.load_asset("/Game/Megaplant_Library/Tree_Norway_Spruce/Instances/Branch_Norway_Spruce_Hanging_01")
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    for lt_name in ["MAX_AVAILABLE", "HI_RES_SOURCE_MODEL", "SOURCE_MODEL", "RENDER_DATA"]:
        pass
    dm = unreal.DynamicMesh()
    dm, oc = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, opts, lod)
    P("default copy tris", dm.get_triangle_count(), "asset lod0", sm.get_num_triangles(0))
    # try lod types
    enum = getattr(unreal, "GeometryScriptLODType", None)
    if enum:
        for name in dir(enum):
            if name.startswith("_"):
                continue
            try:
                lod2 = unreal.GeometryScriptMeshReadLOD()
                lod2.set_editor_property("lod_type", getattr(enum, name))
                dm2 = unreal.DynamicMesh()
                dm2, oc2 = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm2, opts, lod2)
                P("lodtype", name, dm2.get_triangle_count())
            except Exception as e:
                P("lodtype", name, "err", str(e)[:120])
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\lod.txt","w",encoding="utf-8").write("\n".join(OUT))
