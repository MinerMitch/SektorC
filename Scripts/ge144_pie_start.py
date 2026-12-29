
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    print("ALREADY_IN_PIE")
else:
    les.editor_request_begin_play()
    print("BEGIN_REQUESTED")
