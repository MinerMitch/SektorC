import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
if sa:
    sa.set_editor_property("do_collision_test", True)
    sa.set_editor_property("target_arm_length", 400.0)
cars = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn)}
car = cars["BP_Auto_Salzstrasse37"]
l = car.get_actor_location()
print("BEFORE", "(%.1f, %.1f, %.1f)" % (l.x,l.y,l.z), car.get_actor_rotation())
pc.possess(car)
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mv.set_handbrake_input(False)
mv.set_brake_input(0.0)
mv.set_steering_input(0.0)
mv.set_throttle_input(0.6)
print("possessed", pc.get_controlled_pawn().get_actor_label())
