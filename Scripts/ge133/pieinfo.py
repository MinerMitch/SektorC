import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
print("IN_PIE", les.is_in_play_in_editor())
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=unreal.GameplayStatics.get_player_pawn(w,0)
print("pawn", pawn.get_actor_label(), pawn.get_class().get_name(), pawn.get_actor_location(), pawn.get_actor_rotation())
print("viewtarget", pc.get_view_target().get_actor_label())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
    print("P", a.get_actor_label(), a.get_class().get_name(), a.get_actor_location())
