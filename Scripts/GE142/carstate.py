import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
pl = pawn.get_actor_location()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    l = a.get_actor_location(); r = a.get_actor_rotation()
    v = a.get_velocity()
    mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
    pv = mesh.get_physics_linear_velocity() if mesh else v
    print("CAR", a.get_actor_label(), "(%.1f, %.1f, %.1f)" % (l.x,l.y,l.z), "rot p=%.1f y=%.1f r=%.1f" % (r.pitch, r.yaw, r.roll), "speed %.2f kmh" % (pv.length()*0.036))
print("T", unreal.GameplayStatics.get_time_seconds(w))
