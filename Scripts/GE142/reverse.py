import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
car = pc.get_controlled_pawn()
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mv.set_brake_input(0.0)
mv.set_throttle_input(-0.6)
print("reverse", car.get_actor_label(), car.get_actor_location())
