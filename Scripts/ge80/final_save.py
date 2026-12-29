
import unreal
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"FINAL_DIRTY_CHECK: content={len(dc)}, maps={len(dm)}")
