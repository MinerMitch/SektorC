import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    loc = a.get_actor_location()
    rot = a.get_actor_rotation()
    mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
    vel = mesh.get_physics_linear_velocity() if mesh else None
    o, e = a.get_actor_bounds(False)
    print("%s loc=(%.1f,%.1f,%.1f) rot=(p%.1f y%.1f r%.1f) vel=%s bounds_o=(%.0f,%.0f,%.0f) ext=(%.0f,%.0f,%.0f)" % (
        a.get_actor_label(), loc.x, loc.y, loc.z, rot.pitch, rot.yaw, rot.roll,
        vel, o.x, o.y, o.z, e.x, e.y, e.z))
    if mesh:
        print("  sim", mesh.is_simulating_physics(), "mesh", mesh.get_editor_property("skeletal_mesh_asset").get_name())
