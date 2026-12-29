import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
vel = mesh.get_physics_linear_velocity() if mesh else pawn.get_velocity()
spd = (vel.x**2+vel.y**2+vel.z**2)**0.5 * 0.036
print("pawn", pawn.get_actor_label(), pawn.get_actor_location(), "kmh", round(spd,1))
mv = pawn.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
if mv:
    print("throttle", mv.get_throttle_input(), "brake", mv.get_brake_input(), "steer", mv.get_steering_input(), "handbrake", mv.get_handbrake_input())
print("time", unreal.GameplayStatics.get_time_seconds(w))
