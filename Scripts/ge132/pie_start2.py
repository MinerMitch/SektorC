import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "GE132_TempPieCam":
        eas.destroy_actor(a)
cam = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 50000), unreal.Rotator(0, 0, 0))
cam.set_actor_label("GE132_TempPieCam")
cc = cam.capture_component2d
cc.capture_every_frame = False
cc.capture_on_movement = False
les.editor_request_begin_play()
print("SPAWNED_CAM_AND_PIE_REQUESTED")
