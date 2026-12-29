import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
pawn.set_actor_location(unreal.Vector(-16559.3, -7214.9, 2045.0), False, True)
print('moved', pawn.get_actor_location())
