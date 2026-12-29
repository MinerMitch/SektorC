import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
car = pc.get_controlled_pawn()
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mv.set_brake_input(0.0)
mv.set_steering_input(-1.0)
mv.set_throttle_input(-0.8)
print("reverse steer", car.get_actor_location())
