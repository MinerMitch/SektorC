import unreal
m=unreal.load_asset("/Game/SektorC/Props/GTA_World/Bridges/SM_Chemnitz_Bruecke_Fussgaenger")
dm=unreal.DynamicMesh()
dm, out = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(m, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
pool=unreal.DynamicMeshPool()
res=unreal.GeometryScript_MeshDecomposition.split_mesh_by_components(dm, pool)
parts=res[1] if isinstance(res, tuple) else res
print("parts", len(parts))
T41=(-167696.5,-97858.7,4778.79); S=14.0
for k,p in enumerate(parts):
    bb=unreal.GeometryScript_MeshQueries.get_mesh_bounding_box(p)
    mn,mx=bb.min, bb.max
    print(k, "tris", p.get_triangle_count(), "local x", round(mn.x), round(mx.x), "y", round(mn.y), round(mx.y), "z", round(mn.z), round(mx.z), "| world x", round(T41[0]+mn.x*S), round(T41[0]+mx.x*S), "world y", round(T41[1]+mn.y), round(T41[1]+mx.y), "world z", round(T41[2]+mn.z), round(T41[2]+mx.z))
