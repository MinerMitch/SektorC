import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
pawn.set_actor_location(unreal.Vector(-16559.0, -7214.0, 2060.0), False, True)
pc.set_control_rotation(unreal.Rotator(0.0, -6.0, 145.0))
print('placed', pawn.get_actor_location())
