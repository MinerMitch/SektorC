import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
cm = pc.player_camera_manager
print("CAM", cm.get_camera_location(), cm.get_camera_rotation())
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE142/shots/01_spieler_salzstrasse_start.png")
print("SHOT")
