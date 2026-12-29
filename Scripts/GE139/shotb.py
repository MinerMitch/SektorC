import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
print("controlled", pc.get_controlled_pawn().get_actor_label(), pc.get_controlled_pawn().get_actor_location())
print("cam", pc.player_camera_manager.get_camera_location(), pc.player_camera_manager.get_camera_rotation())
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE139/shots/01b.png")
print("shot")
