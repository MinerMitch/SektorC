import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if isinstance(a, unreal.SceneCapture2D):
        print('destroy', a.get_actor_label(), a.get_actor_location())
        eas.destroy_actor(a)
print('left', [a.get_actor_label() for a in eas.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)])
print('save map', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('dirty', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
