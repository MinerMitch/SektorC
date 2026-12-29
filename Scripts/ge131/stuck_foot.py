import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
pawn.set_actor_location(unreal.Vector(-16559.3, -7214.9, 2045.0), False, True)
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-5.0, yaw=-30.65))
def veh(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
        if a.get_actor_label()==label: return a
car=veh('BP_SektorC_Offroad_Salzstrasse37')
car.set_actor_location_and_rotation(unreal.Vector(-16900.0, -6900.0, 2150.0), unreal.Rotator(roll=92.0, pitch=0.0, yaw=40.0), False, True)
print('setup done')
