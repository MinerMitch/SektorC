
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE121_B95_Roehrsdorf_Guardrails"]
sm=a.static_mesh_component.static_mesh
print(sm.get_path_name(), sm.get_num_triangles(0), sm.get_num_sections(0))
dm = unreal.DynamicMesh()
opt = unreal.GeometryScriptCopyMeshFromAssetOptions()
lod = unreal.GeometryScriptMeshReadLOD()
dm, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, opt, lod)
print(outcome, dm.get_triangle_count(), dm.get_num_connected_components() if hasattr(dm,'get_num_connected_components') else '')
isl = unreal.GeometryScript_MeshDecomposition if hasattr(unreal,'GeometryScript_MeshDecomposition') else None
print([n for n in dir(unreal) if 'GeometryScript_Mesh' in n])
