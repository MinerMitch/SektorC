
import unreal
for n in ["GeometryScriptMeshReadLOD", "GeometryScriptCopyMeshFromAssetOptions", "GeometryScriptCollisionFromMeshOptions", "GeometryScriptSetStaticMeshCollisionOptions", "GeometryScriptLODType"]:
    c = getattr(unreal, n, None)
    if c is None: print(n, "missing"); continue
    try: print(n, c.__doc__[:800])
    except Exception as e: print(n, e)
print(unreal.GeometryScript_Collision.set_static_mesh_custom_complex_collision.__doc__)
print(unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2.__doc__)
