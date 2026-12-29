import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
px,py=-20350.0,-2700.0
pawn.set_actor_location(unreal.Vector(px,py,2320.0), False, True)
yaw=math.degrees(math.atan2(-3250-py, -19400-px))
pc.set_control_rotation(unreal.Rotator(roll=0.0,pitch=-10.0,yaw=yaw))
print("pawn", pawn.get_actor_location(), yaw)
