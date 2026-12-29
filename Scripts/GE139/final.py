import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
print("SAVE", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
dm = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dc = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print("DIRTY_MAPS", len(dm), [p.get_name() for p in dm])
print("DIRTY_CONTENT", len(dc), [p.get_name() for p in dc])
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a and (isinstance(a, unreal.WheeledVehiclePawn) or isinstance(a, unreal.PlayerStart)):
        loc = a.get_actor_location()
        print("%s|%s|(%.1f, %.1f, %.1f)|yaw %.1f" % (a.get_actor_label(), a.get_class().get_name(), loc.x, loc.y, loc.z, a.get_actor_rotation().yaw))
print("PS_COUNT", sum(1 for a in eas.get_all_level_actors() if a and isinstance(a, unreal.PlayerStart)))
