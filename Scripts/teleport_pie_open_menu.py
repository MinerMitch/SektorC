import unreal
gw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pc.open_teleport_menu()
print("MENU", pc.is_teleport_menu_open())
print("DRIVING", pc.is_driving_vehicle())
print("PAWN", unreal.GameplayStatics.get_player_pawn(gw, 0).get_class().get_name())
