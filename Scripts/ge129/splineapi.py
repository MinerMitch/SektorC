import unreal
unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()
import builtins
try: unreal.unregister_slate_post_tick_callback(builtins._ge129_h[0])
except Exception: pass
print([n for n in dir(unreal.SplineComponent) if not n.startswith("_")])
