import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print(les.editor_request_begin_play.__doc__)
les.editor_request_begin_play()
print("requested begin play")
