import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if "DayNight" in a.get_class().get_name():
        a.set_time_of_day(13.5)
        print("TIME", a.get_formatted_time_string())
print("controlled", pawn.get_actor_label(), pawn.get_class().get_name(), pawn.get_actor_location())
pc.set_control_rotation(unreal.Rotator(0.0, -10.0, -34.7))
print("ctrl", pc.get_control_rotation())
