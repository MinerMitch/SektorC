import unreal
path = "/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig"
before = unreal.load_asset(path)
props = {p: before.get_editor_property(p) for p in ("compression_settings","lod_group","mip_gen_settings","srgb","never_stream","filter")}
t = unreal.AssetImportTask()
t.filename = r"C:\Users\heini\ge133_stage\T_Minimap_Chemnitz_Leipzig_GE133.png"
t.destination_path = "/Game/SektorC/UI"
t.destination_name = "T_Minimap_Chemnitz_Leipzig"
t.replace_existing = True
t.automated = True
t.save = False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
tex = unreal.load_asset(path)
for p, v in props.items():
    tex.set_editor_property(p, v)
print("SIZE", tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
for p in props: print(p, tex.get_editor_property(p))
print("SAVED", unreal.EditorAssetLibrary.save_loaded_asset(tex, False))
ex = unreal.AssetExportTask(); ex.object = tex; ex.filename = "C:/Users/heini/ge133_stage/ue_after_import.png"; ex.automated = True; ex.replace_identical = True; ex.prompt = False
print("EXPORT", unreal.Exporter.run_asset_export_task(ex))
print("DIRTY_CONTENT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), "DIRTY_MAPS", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
