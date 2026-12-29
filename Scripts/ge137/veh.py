import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=None
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    print('VEH', a.get_actor_label(), a.get_class().get_name(), a.get_actor_location())
    if a.get_actor_label()=='BP_Auto_Salzstrasse37': car=a
pc.possess(car)
print('controlled', pc.get_controlled_pawn().get_actor_label())
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
print('mv', mv)
if mv:
    print([m for m in dir(mv) if 'throttle' in m.lower() or 'steer' in m.lower() or 'brake' in m.lower()])
