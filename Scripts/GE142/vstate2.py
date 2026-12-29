import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
car = pc.get_controlled_pawn()
print("controlled", car.get_actor_label(), "possessed by", car.get_controller().get_name() if car.get_controller() else None)
mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
for prop in ("handbrake_input","brake_input","throttle_input","steering_input"):
    try:
        print(prop, mv.get_editor_property(prop))
    except Exception as e:
        print(prop, "n/a")
print("gear", mv.get_current_gear(), "rpm", round(mv.get_engine_rotation_speed()), "fwd speed", mv.get_forward_speed())
mesh = car.get_component_by_class(unreal.SkeletalMeshComponent)
print("simulating", mesh.is_simulating_physics(), "awake", mesh.is_any_rigid_body_awake() if hasattr(mesh, "is_any_rigid_body_awake") else "?")
mv.set_brake_input(0.0)
mv.set_handbrake_input(False)
mv.set_steering_input(0.0)
mv.set_throttle_input(1.0)
print("full throttle")
