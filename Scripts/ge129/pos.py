import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem); gw=ues.get_game_world()
print("t", unreal.GameplayStatics.get_time_seconds(gw))
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
    m = a.get_component_by_class(unreal.SkeletalMeshComponent)
    print(a.get_actor_label(), a.get_actor_location(), a.get_actor_rotation(), m.get_physics_linear_velocity())
