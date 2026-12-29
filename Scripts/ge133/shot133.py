import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
name=open("C:/Users/heini/ge133_stage/shotname.txt").read().strip()
pc=unreal.GameplayStatics.get_player_controller(w,0)
p=pc.get_controlled_pawn()
print("pawn", p.get_actor_label(), p.get_actor_location(), p.get_actor_rotation(), "speed", p.get_velocity().length())
unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "C:/Users/heini/ge133_stage/"+name)
print("SHOT", name)

