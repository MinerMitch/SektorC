import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
car = pc.get_controlled_pawn()
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
print("gear", mv.get_current_gear(), "fwd", mv.get_forward_speed())
mv.set_throttle_input(0.45)
mv.set_steering_input(0.0)
print("forward")
