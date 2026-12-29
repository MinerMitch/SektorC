import unreal
for f in [
    "/Game/SektorC/UE5_AAA_Upgrade/Trees",
    "/Game/SektorC/UE5_AAA_Upgrade/Grass",
    "/Game/SektorC/UE5_AAA_Upgrade/Buildings",
]:
    if not unreal.EditorAssetLibrary.does_directory_exist(f):
        unreal.EditorAssetLibrary.make_directory(f)
print("ALL_UPGRADE_SUBFOLDERS_READY")
print("QA_IN_PIE:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("QA_DIRTY_MAPS:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("QA_DIRTY_CONTENT:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))