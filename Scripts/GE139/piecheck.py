import unreal, math
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("GAMEWORLD", w.get_path_name() if w else None)
if w:
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pawn = pc.get_controlled_pawn() if pc else None
    print("PC", pc.get_class().get_name() if pc else None)
    print("PAWN", pawn.get_actor_label() if pawn else None, pawn.get_class().get_name() if pawn else None, pawn.get_actor_location() if pawn else None, pawn.get_actor_rotation() if pawn else None)
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
        loc = a.get_actor_location()
        print("PAWN|%s|%s|%.1f|%.1f|%.1f|yaw=%.1f|pitch=%.1f|roll=%.1f" % (a.get_actor_label(), a.get_class().get_name(), loc.x, loc.y, loc.z, a.get_actor_rotation().yaw, a.get_actor_rotation().pitch, a.get_actor_rotation().roll))
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart):
        loc = a.get_actor_location()
        print("PS", a.get_actor_label(), loc, a.get_actor_rotation().yaw)
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        if a.get_actor_label()=="SektorC_DayNightManager" or "DayNight" in a.get_class().get_name():
            try:
                a.set_time_of_day(13.5)
                print("TIME", a.get_formatted_time_string())
            except Exception as e:
                print("TIMEERR", e)
