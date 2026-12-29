import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
mv = pawn.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
mesh = pawn.get_component_by_class(unreal.SkeletalMeshComponent)
vel = mesh.get_physics_linear_velocity()
l = pawn.get_actor_location()
print("controlled", pawn.get_actor_label(), "(%.1f, %.1f, %.1f)" % (l.x,l.y,l.z), "kmh %.1f" % (vel.length()*0.036))
print("gear", mv.get_current_gear(), "target", mv.get_target_gear(), "rpm", mv.get_engine_rotation_speed(), "throttle", mv.get_editor_property("throttle_input") if True else None)
try:
    print("handbrake", mv.get_editor_property("handbrake_input"))
except Exception as e:
    print("hb err", e)
