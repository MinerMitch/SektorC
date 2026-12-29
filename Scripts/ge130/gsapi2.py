
import unreal
for n in ["GeometryScriptCreateNewStaticMeshAssetOptions","GeometryScriptCopyMeshToAssetOptions"]:
    o=getattr(unreal,n)()
    print(n, [p for p in dir(o) if not p.startswith("_") and p not in dir(unreal.Object)])
print(unreal.GeometryScript_MeshEdits.delete_triangles_from_mesh.__doc__)
print(unreal.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh.__doc__)
print(unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh.__doc__)
