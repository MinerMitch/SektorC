import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
print('loc', car.get_actor_location(), 'speed', car.get_velocity().length(), 'throttle', mv.get_throttle_input(), 'brake', mv.get_brake_input(), 'hand', mv.get_handbrake_input())
