import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
if w:
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    pawn = pc.get_controlled_pawn()
    print("CONTROLLED", pawn.get_actor_label() if pawn else None, pawn.get_class().get_name() if pawn else None, pawn.get_actor_location() if pawn else None)
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
        c = a.get_controller()
        print("P", a.get_actor_label(), a.get_class().get_name(), a.get_actor_location(), "ctrl", c.get_name() if c else None, "speed %.1f" % (a.get_velocity().length()*0.036))
