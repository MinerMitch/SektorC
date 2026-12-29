import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("editor_world:", ues.get_editor_world())
print("game_world:", ues.get_game_world())
print("is_in_pie:", les.is_in_play_in_editor() if hasattr(les, "is_in_play_in_editor") else "N/A")
if les and hasattr(les, "get_current_level"):
    print("current_level:", les.get_current_level())
# Check if L_Schlossberg needs loading or if PIE is active
if not ues.get_editor_world() and not ues.get_game_world():
    print("No world loaded! Checking processes / loading L_Schlossberg? Wait - just reporting first.")
