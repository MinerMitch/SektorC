import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
def veh(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
        if a.get_actor_label()==label: return a
def info(a):
    l=a.get_actor_location(); r=a.get_actor_rotation()
    m=a.get_component_by_class(unreal.SkeletalMeshComponent)
    v=m.get_physics_linear_velocity().length() if m else -1
    av=m.get_physics_angular_velocity_in_degrees().length() if m else -1
    return "loc=(%.0f, %.0f, %.0f) rot=(p%.1f, y%.1f, r%.1f) v=%.1f av=%.1f"%(l.x,l.y,l.z,r.pitch,r.yaw,r.roll,v,av)
car=veh('BP_SektorC_Offroad_Salzstrasse37')
print("player", pawn.get_actor_label(), info(pawn), "ctrl", pc.get_control_rotation())
print("car before", info(car))
# verkeilen: Auto auf die Seite legen und wegversetzen
l=car.get_actor_location()
car.set_actor_location_and_rotation(unreal.Vector(l.x+300,l.y+200,l.z+150), unreal.Rotator(roll=95.0, pitch=10.0, yaw=20.0), False, True)
m=car.get_component_by_class(unreal.SkeletalMeshComponent)
print("car stuck", info(car))
pc.reset_player_vehicle()
print("car after reset", info(car))
print("player after", info(pawn))
