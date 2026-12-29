
import unreal
L=unreal.EditorLoadingAndSavingUtils
print("DIRTY", [p.get_name() for p in L.get_dirty_content_packages()], [p.get_name() for p in L.get_dirty_map_packages()])
try: print("PIE", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
except Exception as e: print("PIEERR",e)
print("GAMEWORLD", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world())

