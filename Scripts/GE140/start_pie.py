
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not les.is_in_play_in_editor():
    les.editor_play_simulate() if False else les.editor_request_begin_play()
    print("Requested Begin Play (PIE)")
else:
    print("Already in PIE")
