import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    l=a.get_actor_location()
    if ((l.x+14800)**2+(l.y+7160)**2)**0.5<900 or ((l.x+15376)**2+(l.y+6744)**2)**0.5<900:
        print('NEAR', a.get_actor_label(), a.get_class().get_name(), round(l.x), round(l.y), round(l.z))
