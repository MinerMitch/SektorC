import unreal
print([m for m in dir(unreal.GeometryScript_MeshEdits) if "tri" in m.lower()])
print(unreal.GeometryScript_MeshEdits.delete_triangles_from_mesh.__doc__)
print(unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh.__doc__)
print(unreal.GeometryScript_MeshEdits.set_vertex_position.__doc__)
print(unreal.GeometryScript_MeshEdits.set_all_mesh_vertex_positions.__doc__)
