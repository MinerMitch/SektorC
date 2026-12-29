import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("pawn", pawn.get_actor_location(), pawn.get_actor_rotation())
print("ctrl", pc.get_control_rotation())
# camera
pcm = pc.player_camera_manager
print("cam", pcm.get_camera_location(), pcm.get_camera_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn):
    print(a.get_actor_label(), a.get_actor_location())
