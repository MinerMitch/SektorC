
import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("Before IN_PIE:", les.is_in_play_in_editor())
if not les.is_in_play_in_editor():
    # Check available play methods
    methods = [m for m in dir(les) if "play" in m.lower()]
    print("Play methods:", methods)
    les.editor_request_begin_play()
    print("Called editor_request_begin_play")
