import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    l=a.get_actor_location()
    if abs(l.x+19500)<6000 and abs(l.y+3100)<6000 and not a.get_actor_label().startswith("GE127_Traffic"):
        print(a.get_actor_label(), a.get_class().get_name(), round(l.x), round(l.y), round(l.z), "")

