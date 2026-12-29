import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    cn=a.get_class().get_name()
    if any(k in cn.lower() for k in ["vehicle","car","offroad","patrol"]): print(a.get_actor_label(), cn, a.get_actor_location())
