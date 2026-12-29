
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
a=acts["CRO_NWO_Roads_Overlay"]
c=a.get_component_by_class(unreal.StaticMeshComponent)
m=c.static_mesh
dm=unreal.DynamicMesh()
opts=unreal.GeometryScriptCopyMeshFromAssetOptions()
lod=unreal.GeometryScriptMeshReadLOD()
lod.lod_type=unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL
r=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(m, dm, opts, lod)
dm=r[0]
tri=unreal.GeometryScript_MeshQueries.get_all_triangle_indices(dm, True)
print([type(x).__name__ for x in tri])
tl=tri[1]
arr = tl.convert_triangle_list_to_array()
print("n", len(arr), arr[:3], "tri count", dm.get_triangle_count())
print([x for x in dir(unreal) if x.startswith("GeometryScript_List")])
