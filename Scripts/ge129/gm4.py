
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE121_B95_Roehrsdorf_Guardrails"]
sm=a.static_mesh_component.static_mesh
dm = unreal.DynamicMesh()
dm, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
Q=unreal.GeometryScript_MeshQueries
r=Q.get_all_triangle_i_ds(dm); print([type(x) for x in r])
ids=[x for x in r if not isinstance(x,(unreal.DynamicMesh,bool))][0]
tl = unreal.GeometryScript_List.convert_index_list_to_array(ids)
print(len(tl), tl[:3])
print(Q.get_triangle_indices(dm, tl[0]))
print(Q.get_triangle_positions(dm, tl[0]))
print(Q.get_all_vertex_positions(dm)[1:2])
