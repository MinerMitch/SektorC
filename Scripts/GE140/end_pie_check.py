
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE_BEFORE:", les.is_in_play_in_editor())
if les.is_in_play_in_editor():
    les.editor_request_end_play()
    print("REQUESTED_END_PLAY")
