
import unreal
EAL = unreal.EditorAssetLibrary
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
dst_dir = "/Game/SektorC/LeipzigRouteFix_GE129"
targets = {
 "SM_Gelaende_Nord": "Gelaende_Nord",
 "SM_Gelaende_NordOst_Lulatsch": "Gelaende_NordOst_Lulatsch",
 "SM_Gelaende_NordWest": "Gelaende_NordWest",
 "SM_Gelaende_Ost": "Gelaende_Ost",
 "SM_Gelaende_Chemnitz_West": "Gelaende_Chemnitz_West",
}
actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for lab, short in targets.items():
    a = actors[lab]
    c = a.get_components_by_class(unreal.StaticMeshComponent)[0]
    src = c.static_mesh
    src_path = src.get_path_name().split(".")[0]
    if "LeipzigRouteFix_GE129" in src_path:
        print("already", lab); continue
    mats = [c.get_material(i) for i in range(c.get_num_materials())]
    coll_path = dst_dir + "/SM_GE129_Coll_" + short
    vis_path = dst_dir + "/SM_GE129_" + short + "_CollFix"
    if not EAL.does_asset_exist(coll_path): EAL.duplicate_asset(src_path, coll_path)
    if not EAL.does_asset_exist(vis_path): EAL.duplicate_asset(src_path, vis_path)
    coll = unreal.load_asset(coll_path); vis = unreal.load_asset(vis_path)
    ns = sms.get_nanite_settings(coll); ns.set_editor_property("enabled", False); sms.set_nanite_settings(coll, ns, True)
    dm = unreal.DynamicMesh()
    lod = unreal.GeometryScriptMeshReadLOD(); lod.set_editor_property("lod_type", unreal.GeometryScriptLODType.HI_RES_SOURCE_MODEL)
    unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh_v2(src, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod, True)
    unreal.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(dm, coll, unreal.GeometryScriptCopyMeshToAssetOptions(), unreal.GeometryScriptMeshWriteLOD(), True)
    ok = unreal.GeometryScript_Collision.set_static_mesh_custom_complex_collision(vis, coll, True, True)
    c.set_static_mesh(vis)
    for i, m in enumerate(mats):
        if m: c.set_material(i, m)
    EAL.save_asset(coll_path); EAL.save_asset(vis_path)
    print(lab, "dm", dm.get_triangle_count(), "coll", coll.get_num_triangles(0), "custom", ok, "->", c.static_mesh.get_name(), [m.get_name() if m else None for m in mats])
