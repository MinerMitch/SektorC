import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cars = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn)}
sports = cars["BP_Auto_Salzstrasse37"]
mv = sports.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mv.set_throttle_input(0.0)
mv.set_brake_input(1.0)
car = cars["BP_SektorC_Offroad_Salzstrasse37"]
print("patrol before", car.get_actor_location())
pc.possess(car)
mv2 = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mv2.set_handbrake_input(False)
mv2.set_brake_input(0.0)
mv2.set_steering_input(0.0)
mv2.set_throttle_input(1.0)
print("possessed", pc.get_controlled_pawn().get_actor_label())
