import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
mv = pawn.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
print("controlled", pawn.get_actor_label())
if mv:
    print("before throttle", mv.get_throttle_input(), "brake", mv.get_brake_input(), "handbrake", mv.get_handbrake_input())
    mv.set_handbrake_input(False)
    mv.set_brake_input(0.0)
    mv.set_throttle_input(1.0)
    print("after", mv.get_throttle_input())
