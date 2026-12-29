import unreal
print([n for n in dir(unreal.GameplayStatics) if "spawn" in n.lower()])
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print([n for n in dir(w) if "spawn" in n.lower()])
