import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print("DIRTY_CONTENT_BEFORE", [p.get_name() for p in dc])
print("DIRTY_MAPS_BEFORE", [p.get_name() for p in dm])
if dc or dm:
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("DIRTY_CONTENT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
print("DIRTY_MAPS", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
ex = unreal.AssetExportTask(); ex.object = unreal.load_asset("/Game/SektorC/UI/T_Minimap_Chemnitz_Leipzig"); ex.filename = "C:/Users/heini/ge133_stage/ue_final.png"; ex.automated = True; ex.replace_identical = True; ex.prompt = False
print("EXPORT", unreal.Exporter.run_asset_export_task(ex))
