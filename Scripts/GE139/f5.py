import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_class().get_name(), pawn.get_actor_location())
try:
    pc.reset_player_vehicle()
    print("reset called")
except Exception as e:
    print("reset err", e)
print("after", pc.get_controlled_pawn().get_actor_label(), pc.get_controlled_pawn().get_actor_location(), pc.get_controlled_pawn().get_actor_rotation())
