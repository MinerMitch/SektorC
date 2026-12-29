import unreal, math
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("pawn", pawn.get_actor_label(), pawn.get_class().get_name(), pawn.get_actor_location(), pawn.get_actor_rotation())
print("ctrl", pc.get_control_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
    print("P", a.get_actor_label(), a.get_class().get_name(), a.get_actor_location(), "yaw", round(a.get_actor_rotation().yaw,1))
