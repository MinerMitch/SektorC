import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if "DayNight" in a.get_class().get_name():
        a.set_time_of_day(13.5)
        print("TIME", a.get_formatted_time_string())
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
pl = pawn.get_actor_location()
print("PAWN (%.1f, %.1f, %.1f) yaw %.1f" % (pl.x, pl.y, pl.z, pawn.get_actor_rotation().yaw), "ctrl", pc.get_control_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    l = a.get_actor_location()
    print("CAR", a.get_actor_label(), "(%.1f, %.1f, %.1f)" % (l.x,l.y,l.z), "bearing %.1f" % math.degrees(math.atan2(l.y-pl.y, l.x-pl.x)), "dist %.1fm" % (math.hypot(l.x-pl.x, l.y-pl.y)/100))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE142/shots/01_spieler_salzstrasse_start.png")
print("SHOT")
