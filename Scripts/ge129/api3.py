
import unreal
print([x for x in dir(unreal.GeometryScriptLODType) if x[0] != "_"])
print(unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh.__doc__)
dm = unreal.DynamicMesh()
src = unreal.load_asset("/Game/SektorC/PhotoPass13_GE123/Meshes/SM_GE123_P13_SM_Gelaende_West_Carved")
for lt in [x for x in dir(unreal.GeometryScriptLODType) if x[0] != "_"]:
    lod = unreal.GeometryScriptMeshReadLOD()
    lod.set_editor_property("lod_type", getattr(unreal.GeometryScriptLODType, lt))
    lod.set_editor_property("lod_index", 0)
    opts = unreal.GeometryScriptCopyMeshFromAssetOptions()
    try:
        r = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(src, dm, opts, lod, True)
        print(lt, dm.get_triangle_count(), r[1] if isinstance(r, tuple) else r)
    except Exception as e:
        print(lt, "ERR", str(e)[:200])
