import unreal
pk = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("saving", [p.get_name() for p in pk])
print("saved", unreal.EditorLoadingAndSavingUtils.save_packages(pk, False))
print("dirty_content", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
print("dirty_maps", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
