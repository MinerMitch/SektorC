import unreal
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
m=car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
print("paused", unreal.GameplayStatics.is_game_paused(w), "dil", unreal.GameplayStatics.get_global_time_dilation(w))
for p in ("requires_controller_for_inputs","engine_setup","mechanical_sim_enabled"):
    try: print(p, m.get_editor_property(p))
    except Exception as e: print(p, "ERR", str(e)[:80])
sm=car.get_component_by_class(unreal.SkeletalMeshComponent)
print("sim", sm.is_simulating_physics(), "awake", sm.is_any_rigid_body_awake() if hasattr(sm,"is_any_rigid_body_awake") else "")
print("ctrl", car.get_controller().get_class().get_name() if car.get_controller() else None)
print([n for n in dir(m) if "input" in n.lower() or "hand" in n.lower()])
