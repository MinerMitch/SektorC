import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if "DayNight" in a.get_class().get_name():
        a.set_time_of_day(13.5)
        print("TIME", a.get_formatted_time_string())
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("PAWN", pawn.get_actor_label(), pawn.get_actor_location())
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
print("arm", sa.get_editor_property("target_arm_length"), "coll", sa.get_editor_property("do_collision_test"))
print("CTRL", pc.get_control_rotation())
