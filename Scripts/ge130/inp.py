import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
print([n for n in dir(pc) if 'input' in n.lower() or 'key' in n.lower()])
print([n for n in dir(unreal) if 'Input' in n and ('Sim' in n or 'Library' in n or 'Debug' in n)])
print('pawn', pc.get_controlled_pawn().get_actor_label())
