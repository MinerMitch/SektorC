import unreal, math, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
try: unreal.unregister_slate_post_tick_callback(__import__('builtins')._ge129_h[0])
except Exception: pass
if les.is_in_play_in_editor(): les.editor_request_end_play()
