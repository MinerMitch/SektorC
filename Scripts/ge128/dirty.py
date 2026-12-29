import unreal
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("dirty_content", [p.get_name() for p in dc])
print("dirty_maps", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
