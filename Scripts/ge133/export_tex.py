import unreal
tex = unreal.load_asset("/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig")
print("TEX", tex.get_path_name(), tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
for p in ("compression_settings","lod_group","mip_gen_settings","srgb","never_stream"):
    print(p, tex.get_editor_property(p))
t = unreal.AssetExportTask()
t.object = tex
t.filename = "C:/Users/heini/ge133_stage/ue_minimap_export.png"
t.automated = True
t.replace_identical = True
t.prompt = False
print("EXPORT", unreal.Exporter.run_asset_export_task(t))
dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print("DIRTY_CONTENT", len(dirty_c), "DIRTY_MAPS", len(dirty_m))
