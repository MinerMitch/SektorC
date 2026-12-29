import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
caps=[a.get_actor_label() for a in eas.get_all_level_actors() if isinstance(a, unreal.SceneCapture2D)]
print('scene captures', caps)
print('save map', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
print('save dirty', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
print('dirty', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
