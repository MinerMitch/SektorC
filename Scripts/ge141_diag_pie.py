import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE=", les.is_in_play_in_editor())
unreg = unreal.unregister_tick_callbacks_for_module("__main__")
print("UNREG=", unreg)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
    print("ENDED_PIE")
