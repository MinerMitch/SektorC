import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "GE132_TempPieCam":
        eas.destroy_actor(a)
les.save_current_level()
print("IN_PIE:", les.is_in_play_in_editor(), "CLEANED_TEMP_CAM_AND_SAVED")
