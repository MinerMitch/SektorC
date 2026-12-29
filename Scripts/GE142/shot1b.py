import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
pc.set_control_rotation(unreal.Rotator(roll=0.0, pitch=-8.0, yaw=77.0))
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
if sa:
    print("ARM", sa.get_editor_property("target_arm_length"))
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE142/shots/01_spieler_salzstrasse_start.png")
print("SHOT")
