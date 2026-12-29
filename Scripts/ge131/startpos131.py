import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
pawn.set_actor_location(unreal.Vector(-19000.0,-4000.0,2060.0), False, True)
pc.set_control_rotation(unreal.Rotator(roll=0.0,pitch=-8.0,yaw=110.0))
print("pawn", pawn.get_actor_location(), pc.get_control_rotation())
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn):
    print(a.get_actor_label(), a.get_class().get_name(), a.get_actor_location(), a.get_actor_rotation())
