
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
a={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE121_B95_Roehrsdorf_Guardrails"]
sm=a.static_mesh_component.static_mesh
dm = unreal.DynamicMesh()
dm, outcome = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), unreal.GeometryScriptMeshReadLOD())
Q=unreal.GeometryScript_MeshQueries
r=Q.get_all_triangle_i_ds(dm)
ids=[x for x in r if not isinstance(x,(unreal.DynamicMesh,bool))][0]
tl = unreal.GeometryScript_List.convert_index_list_to_array(ids)
tris=[]
for t in tl:
    idx = Q.get_triangle_indices(dm, t)[0]
    p = Q.get_triangle_positions(dm, t)
    tris.append([t, idx.x, idx.y, idx.z] + [[round(v.x,1),round(v.y,1),round(v.z,1)] for v in (p[1],p[2],p[3])])
json.dump(tris, open("D:/SektorC/Scripts/ge129/guard_tris.json","w"))
print(len(tris), tris[0])
