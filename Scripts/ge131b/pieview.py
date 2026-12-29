import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
p=pc.get_controlled_pawn()
try:
    p.character_movement.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
except Exception as e: print('mv', e)
p.set_actor_enable_collision(True)
p.set_actor_location(unreal.Vector(-16559.3,-7214.9,2045), False, True)
pc.set_control_rotation(unreal.Rotator(roll=0.0,pitch=-8.0,yaw=-30.65))
print(p.get_actor_location())
