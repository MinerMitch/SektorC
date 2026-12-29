import unreal, builtins
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
try:
    unreal.unregister_slate_post_tick_callback(builtins._ge129_h[0])
except Exception as e:
    print("unreg", e)
if les.is_in_play_in_editor():
    les.editor_request_end_play()
print("ended")
