import unreal
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages())
dm = len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
print(f"FINAL_DIRTY: content={dc} maps={dm}")
