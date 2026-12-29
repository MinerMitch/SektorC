
import unreal
EAL = unreal.EditorAssetLibrary
dst_dir = "/Game/SektorC/LeipzigRouteFix_GE129"
if not EAL.does_directory_exist(dst_dir):
    EAL.make_directory(dst_dir)
src_path = "/Game/SektorC/PhotoPass13_GE123/Meshes/SM_GE123_P13_SM_Gelaende_West_Carved"
coll_path = dst_dir + "/SM_GE129_Coll_Gelaende_West"
vis_path = dst_dir + "/SM_GE129_Gelaende_West_CollFix"
if not EAL.does_asset_exist(coll_path):
    EAL.duplicate_asset(src_path, coll_path)
if not EAL.does_asset_exist(vis_path):
    EAL.duplicate_asset(src_path, vis_path)
coll = unreal.load_asset(coll_path)
vis = unreal.load_asset(vis_path)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
ns = sms.get_nanite_settings(coll)
ns.set_editor_property("enabled", False)
sms.set_nanite_settings(coll, ns, True)
dm = unreal.DynamicMesh()
lod = unreal.GeometryScriptMeshReadLOD()
lod.set_editor_property("lod_type", unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL)
src = unreal.load_asset(src_path)
unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod, True)
print("dm tris", dm.get_triangle_count())
opts = unreal.GeometryScriptCopyMeshToAssetOptions()
wlod = unreal.GeometryScriptMeshWriteLOD()
r = unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, coll, opts, wlod, True)
print("write", r[1] if isinstance(r, tuple) else r, "coll lod0 tris", coll.get_num_triangles(0), "nanite", coll.get_editor_property("nanite_settings").get_editor_property("enabled"))
ok = unreal.GeometryScript_Collision.set_static_mesh_custom_complex_collision(vis, coll, True, True)
print("custom", ok, unreal.GeometryScript_Collision.static_mesh_has_customized_collision(vis))
EAL.save_asset(coll_path)
EAL.save_asset(vis_path)
print("saved")
