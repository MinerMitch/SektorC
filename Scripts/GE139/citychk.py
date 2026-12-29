import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    if "City" in a.get_actor_label() or "vehicle02" in a.get_class().get_name() or "GE139" in a.get_actor_label():
        loc = a.get_actor_location(); rot = a.get_actor_rotation()
        mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
        vel = mesh.get_physics_linear_velocity()
        print("CITY", a.get_actor_label(), a.get_class().get_name(), "(%.1f,%.1f,%.1f)" % (loc.x,loc.y,loc.z), "p%.1f y%.1f r%.1f" % (rot.pitch, rot.yaw, rot.roll), "vel", vel)
