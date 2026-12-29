import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
print("IN_PIE", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
if not gw:
    print("NO_GAME_WORLD")
    raise SystemExit(0)

pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
print("PAWN", pawn.get_class().get_name() if pawn else None)
if pawn:
    loc = pawn.get_actor_location()
    rot = pawn.get_actor_rotation()
    vel = pawn.get_velocity()
    print("LOC %.2f %.2f %.2f YAW %.2f VEL %.2f" % (loc.x, loc.y, loc.z, rot.yaw, vel.length()))
print("DRIVING", pc.is_driving_vehicle() if pc else None)
print("MENU", pc.is_teleport_menu_open() if pc else None)

# vehicles
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
    lab = a.get_actor_label()
    if "Salzstrasse" in lab or "Auto" in lab or "Offroad" in lab or "Sports" in a.get_class().get_name():
        l = a.get_actor_location()
        print("VEH", lab, a.get_class().get_name(), "%.1f %.1f %.1f" % (l.x, l.y, l.z))
