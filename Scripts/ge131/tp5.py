import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
x,y,z=-185276.0,-98056.0,5238.0
yaw=math.degrees(math.atan2(-97795+98056, -188157+185276))
car.set_actor_location_and_rotation(unreal.Vector(x,y,z+120), unreal.Rotator(roll=0.0,pitch=0.0,yaw=yaw), False, True)
sm=car.get_component_by_class(unreal.SkeletalMeshComponent)
sm.set_physics_linear_velocity(unreal.Vector(0,0,0), False); sm.set_physics_angular_velocity_in_degrees(unreal.Vector(0,0,0), False)
pc.set_control_rotation(unreal.Rotator(roll=0.0,pitch=-6.0,yaw=yaw))
print("set", car.get_actor_location(), car.get_actor_rotation(), yaw)
