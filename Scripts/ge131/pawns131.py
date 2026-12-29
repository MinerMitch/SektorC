import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
    print(a.get_actor_label(), a.get_class().get_name(), a.get_actor_location(), a.get_actor_rotation())
