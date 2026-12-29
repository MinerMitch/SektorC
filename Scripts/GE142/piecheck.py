import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("GAMEWORLD", w.get_path_name() if w else None)
print("TIME", unreal.GameplayStatics.get_time_seconds(w))
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
l = pawn.get_actor_location()
print("PAWN", pawn.get_actor_label(), pawn.get_class().get_name(), "(%.1f, %.1f, %.1f)" % (l.x,l.y,l.z), "yaw %.1f" % pawn.get_actor_rotation().yaw)
for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
    m = c.get_editor_property("skeletal_mesh_asset")
    print("  skel", c.get_name(), m.get_name() if m else None)
traff = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name()=="BP_AAA_TrafficVehicle_C" or "TrafficVehicle" in a.get_class().get_name()]
print("TRAFFIC_VEHICLES_PIE", len(traff), [a.get_actor_label() for a in traff])
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    cn = a.get_class().get_name()
    if "TrafficManager" in cn:
        print("MGR", a.get_actor_label(), "bEnableTraffic", a.get_editor_property("bEnableTraffic"), "tick", a.is_actor_tick_enabled())
peds = [a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_class().get_name()=="BP_AAA_Pedestrian_C"]
print("PEDESTRIANS_PIE", len(peds))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    l = a.get_actor_location(); r = a.get_actor_rotation()
    mesh = a.get_component_by_class(unreal.SkeletalMeshComponent)
    print("CAR|%s|%s|(%.1f, %.1f, %.1f)|p=%.1f y=%.1f r=%.1f" % (a.get_actor_label(), a.get_class().get_name(), l.x,l.y,l.z, r.pitch, r.yaw, r.roll))
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart):
    l = a.get_actor_location()
    print("PS", a.get_actor_label(), "(%.2f, %.2f, %.2f)" % (l.x,l.y,l.z), "yaw %.2f" % a.get_actor_rotation().yaw)
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if "DayNight" in a.get_class().get_name() or a.get_actor_label()=="SektorC_DayNightManager":
        try:
            print("DAYNIGHT", a.get_actor_label(), a.get_formatted_time_string())
        except Exception as e:
            print("DAYNIGHT err", e)
