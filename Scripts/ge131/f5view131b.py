import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
cx,cy=-16549.0,-6939.0
px,py=cx+650.0, cy+250.0
pawn.set_actor_location(unreal.Vector(px,py,2100.0), False, True)
yaw=math.degrees(math.atan2(cy-py, cx-px))
pc.set_control_rotation(unreal.Rotator(roll=0.0,pitch=-6.0,yaw=yaw))
print("pawn", pawn.get_actor_location(), yaw)
