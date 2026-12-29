import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
def info(a):
    l=a.get_actor_location(); r=a.get_actor_rotation()
    m=a.get_component_by_class(unreal.SkeletalMeshComponent)
    v=m.get_physics_linear_velocity().length() if m else -1
    return "loc=(%.0f, %.0f, %.0f) rot=(p%.1f, y%.1f, r%.1f) v=%.1f"%(l.x,l.y,l.z,r.pitch,r.yaw,r.roll,v)
print("t", unreal.GameplayStatics.get_time_seconds(w))
print("player", info(pawn))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    if 'Traffic' in a.get_class().get_name(): continue
    print(a.get_actor_label(), a.get_actor_name_or_label() if hasattr(a,'get_actor_name_or_label') else a.get_name(), info(a))
