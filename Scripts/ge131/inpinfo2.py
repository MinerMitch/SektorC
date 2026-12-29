import unreal
print([n for n in dir(unreal.InputLibrary) if not n.startswith('_')])
print([n for n in dir(unreal.EnhancedInputLibrary) if 'inject' in n.lower() or 'input' in n.lower()])
print([n for n in dir(unreal) if 'Slate' in n or 'Automation' in n][:40])
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
for o in unreal.ObjectIterator(unreal.PlayerInput):
    if o.get_outer()==pc:
        print('PI', o, o.get_class().get_name())
        print([n for n in dir(o) if not n.startswith('_')])
