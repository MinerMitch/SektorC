import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
print([n for n in dir(pc) if any(k in n.lower() for k in ['input','key','mouse'])])
print([n for n in dir(unreal) if 'PlayerInput' in n or 'InputKey' in n or 'InputLibrary' in n])
pi = pc.get_editor_property('player_input') if pc else None
print('pi', pi)
if pi: print([n for n in dir(pi) if not n.startswith('_')])
