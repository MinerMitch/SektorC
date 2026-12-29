
import unreal
src = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/PhotoPass12_GE123/Meshes/SM_GE123_CRO_NWO_Roads_Overlay_Smooth")
dm=unreal.DynamicMesh()
opts=unreal.GeometryScriptCopyMeshFromAssetOptions()
lod=unreal.GeometryScriptMeshReadLOD()
r=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(src, dm, opts, lod)
dm=r[0]
print("uv sets", unreal.GeometryScript_MeshQueries.get_num_uv_sets(dm))
for t in [0,100,5000]:
    for s in [0,1]:
        print(t, s, unreal.GeometryScript_UVs.get_mesh_triangle_uv_element_i_ds(dm, s, t)[1:])
