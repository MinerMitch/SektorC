
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
plan=json.load(open(r"D:\SektorC\Scripts\ge130\plan.json"))
dele=[int(x) for x in plan["del"]["CRO_NWO_Roads_Overlay"]]
src_path="/Game/SektorC/PhotoPass12_GE123/Meshes/SM_GE123_CRO_NWO_Roads_Overlay_Smooth"
dst_path="/Game/SektorC/LeipzigerStrFix_GE130/SM_GE130_CRO_NWO_Roads_Overlay_Cut"
if not unreal.EditorAssetLibrary.does_directory_exist("/Game/SektorC/LeipzigerStrFix_GE130"):
    unreal.EditorAssetLibrary.make_directory("/Game/SektorC/LeipzigerStrFix_GE130")
if unreal.EditorAssetLibrary.does_asset_exist(dst_path):
    print("dst exists already")
else:
    dup = unreal.EditorAssetLibrary.duplicate_asset(src_path, dst_path)
    print("dup", dup)
dst = unreal.EditorAssetLibrary.load_asset(dst_path)
src = unreal.EditorAssetLibrary.load_asset(src_path)
dm=unreal.DynamicMesh()
opts=unreal.GeometryScriptCopyMeshFromAssetOptions()
lod=unreal.GeometryScriptMeshReadLOD()
lod.lod_type=unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL
r=unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(src, dm, opts, lod)
dm=r[0]
print("before tris", dm.get_triangle_count())
try:
    il = unreal.GeometryScript_List.convert_array_to_index_list(dele, unreal.GeometryScriptIndexType.TRIANGLE)
except Exception as e:
    print("convert err", e)
    il = unreal.GeometryScript_List.convert_array_to_index_list(dele)
if isinstance(il, tuple): il = il[0]
res = unreal.GeometryScript_MeshEdits.delete_triangles_from_mesh(dm, il)
print("deleted", res, "after", dm.get_triangle_count())
wopts=unreal.GeometryScriptCopyMeshToAssetOptions()
wopts.enable_recompute_normals=False
wopts.enable_recompute_tangents=False
wlod=unreal.GeometryScriptMeshWriteLOD()
wr=unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, dst, wopts, wlod, True)
print("write", wr)
# materials
print("src mats", [ (s.material_slot_name, s.material_interface.get_name() if s.material_interface else None) for s in src.static_materials])
print("dst mats", [ (s.material_slot_name, s.material_interface.get_name() if s.material_interface else None) for s in dst.static_materials])
try:
    print("nanite", src.get_editor_property("nanite_settings").get_editor_property("enabled"), dst.get_editor_property("nanite_settings").get_editor_property("enabled"))
except Exception as e: print("nanite err", e)
print("coll", unreal.EditorStaticMeshLibrary.get_collision_complexity(src), unreal.EditorStaticMeshLibrary.get_collision_complexity(dst))
