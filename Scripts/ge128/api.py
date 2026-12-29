import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print([m for m in dir(les) if "play" in m.lower() or "simulate" in m.lower()])
