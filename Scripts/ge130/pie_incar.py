import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
def veh(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
        if a.get_actor_label()==label: return a
car=veh('BP_SektorC_Offroad_Salzstrasse37')
pc.possess(car)
l=car.get_actor_location()
car.set_actor_location_and_rotation(unreal.Vector(l.x, l.y, l.z+120), unreal.Rotator(roll=90.0, pitch=5.0, yaw=-120.0), False, True)
m=car.get_component_by_class(unreal.SkeletalMeshComponent)
m.set_physics_angular_velocity_in_degrees(unreal.Vector(0,0,60), False)
print("possessed", pc.get_controlled_pawn().get_actor_label())
