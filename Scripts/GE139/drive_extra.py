import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cars = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn)}
for n in ("BP_SektorC_Offroad_Salzstrasse37", "BP_Auto_Salzstrasse37"):
    mv = cars[n].get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
    mv.set_throttle_input(0.0)
    mv.set_brake_input(1.0)
car = cars["BP_VehicleAdvOffroadCar_Sachsenring"]
print("extra before", car.get_actor_location(), car.get_actor_rotation())
pc.possess(car)
mv2 = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mv2.set_handbrake_input(False)
mv2.set_brake_input(0.0)
mv2.set_steering_input(0.0)
mv2.set_throttle_input(1.0)
print("possessed", pc.get_controlled_pawn().get_actor_label())
