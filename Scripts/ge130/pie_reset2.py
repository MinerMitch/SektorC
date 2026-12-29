import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
def veh(label):
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
        if a.get_actor_label()==label: return a
car=veh('BP_SektorC_Offroad_Salzstrasse37')
l=car.get_actor_location()
# Spieler zu Fuss neben das Offroad stellen
pawn.set_actor_location(unreal.Vector(l.x+500, l.y-400, l.z+120), False, True)
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=0.0, yaw=60.0))
# Auto aufs Dach legen
car.set_actor_location_and_rotation(unreal.Vector(l.x-200, l.y+300, l.z+200), unreal.Rotator(roll=180.0, pitch=0.0, yaw=10.0), False, True)
print("stuck set")
