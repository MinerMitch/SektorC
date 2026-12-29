import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_actor_location())
mv = pawn.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
if mv:
    print("throttle", mv.get_throttle_input(), "brake", mv.get_brake_input(), "steer", mv.get_steering_input())
else:
    print("on foot")
print("time", unreal.GameplayStatics.get_time_seconds(w))
