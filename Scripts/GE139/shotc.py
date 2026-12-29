import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_actor_location(), "yaw", round(pawn.get_actor_rotation().yaw,1))
print("cam", pc.player_camera_manager.get_camera_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    loc = a.get_actor_location(); rot = a.get_actor_rotation()
    print(a.get_actor_label(), "(%.1f,%.1f,%.1f) p%.1f y%.1f r%.1f" % (loc.x, loc.y, loc.z, rot.pitch, rot.yaw, rot.roll))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE139/shots/01_spieler_sachsenring_start.png")
print("shot")
