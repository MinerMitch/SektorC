
import unreal, time

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
cmc = pawn.character_movement

# Put camera at nice 3/4 side-rear angle so running stride and jump height are super clear
start_yaw = pawn.get_actor_rotation().yaw
pc.set_control_rotation(unreal.Rotator(pitch=-12.0, yaw=start_yaw + 35.0, roll=0.0))
if sa:
    sa.set_editor_property("target_arm_length", 310.0)

# Clear the track ahead: move pawn slightly to the left of the cars onto open asphalt so we can run & jump freely
start_loc = pawn.get_actor_location()
# Drive along the track direction (yaw = -34.7 deg)
fwd = unreal.MathLibrary.get_forward_vector(unreal.Rotator(0.0, start_yaw, 0.0))
right = unreal.MathLibrary.get_right_vector(unreal.Rotator(0.0, start_yaw, 0.0))
open_loc = unreal.Vector(start_loc.x + right.x * 380.0, start_loc.y + right.y * 380.0, start_loc.z + 5.0)
pawn.set_actor_location(open_loc, False, False)

state = {
    "phase": "run",
    "t": 0.0,
    "run_shot": False,
    "max_walk_spd": 0.0,
    "max_sprint_spd": 0.0,
    "jumped": False,
    "jump_shot": False,
    "max_jump_z": 0.0,
    "landed": False,
    "veh_entered": False,
    "veh_exited": False,
    "veh_shot": False,
    "car": None,
    "handle": None,
    "log": []
}

cars = {a.get_actor_label(): a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.WheeledVehiclePawn)}
car = cars.get("BP_Auto_Salzstrasse37") or (list(cars.values())[0] if cars else None)
state["car"] = car

def finish():
    if state["handle"]:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    with open("D:/SektorC/Scripts/GE140/motion_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(state["log"]))

def on_tick(dt):
    try:
        state["t"] += dt
        ph = state["phase"]

        if ph == "run":
            # Walk/Jog first (0.0 - 0.8s), then Sprint (0.8 - 1.5s)
            if state["t"] < 0.8:
                cmc.set_editor_property("max_walk_speed", 500.0)
            else:
                cmc.set_editor_property("max_walk_speed", 850.0)
            pawn.add_movement_input(fwd, 1.0)
            spd = pawn.get_velocity().length()
            if state["t"] < 0.8:
                state["max_walk_spd"] = max(state["max_walk_spd"], spd)
            else:
                state["max_sprint_spd"] = max(state["max_sprint_spd"], spd)

            if not state["run_shot"] and state["t"] >= 0.95 and spd > 450.0:
                state["run_shot"] = True
                unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/03_m002_laufen.png")
                state["log"].append(f"SHOT_03_RUN t={state['t']:.2f} spd={spd:.1f} loc={pawn.get_actor_location()}")

            if state["t"] >= 2.2:
                state["log"].append(f"RUN_DONE max_walk={state['max_walk_spd']:.1f} max_sprint={state['max_sprint_spd']:.1f}")
                cmc.set_editor_property("max_walk_speed", 500.0)
                state["phase"] = "jump"
                state["t"] = 0.0

        elif ph == "jump":
            pawn.add_movement_input(fwd, 1.0)
            if not state["jumped"] and state["t"] >= 0.25:
                state["jumped"] = True
                state["ground_z"] = pawn.get_actor_location().z
                pawn.jump()
                state["log"].append(f"JUMP_TRIGGERED ground_z={state['ground_z']:.1f}")

            if state["jumped"]:
                dz = pawn.get_actor_location().z - state["ground_z"]
                state["max_jump_z"] = max(state["max_jump_z"], dz)
                falling = cmc.is_falling()
                if not state["jump_shot"] and falling and state["t"] >= 0.50:
                    state["jump_shot"] = True
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/04_m002_sprung.png")
                    state["log"].append(f"SHOT_04_JUMP t={state['t']:.2f} dz={dz:.1f} falling={falling}")
                if state["jump_shot"] and not falling and state["t"] >= 0.9:
                    state["landed"] = True
                    state["log"].append(f"LANDED t={state['t']:.2f} max_dz={state['max_jump_z']:.1f}")
                    state["phase"] = "vehicle"
                    state["t"] = 0.0
            if state["t"] >= 3.0:
                state["log"].append(f"JUMP_TIMEOUT max_dz={state['max_jump_z']:.1f}")
                state["phase"] = "vehicle"
                state["t"] = 0.0

        elif ph == "vehicle":
            if not state["veh_entered"] and state["t"] >= 0.8:
                state["veh_entered"] = True
                if car:
                    pawn.set_actor_hidden_in_game(True)
                    pc.possess(car)
                    mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
                    if mv:
                        mv.set_handbrake_input(False)
                        mv.set_brake_input(0.0)
                        mv.set_throttle_input(0.45)
                    state["log"].append(f"VEHICLE_ENTERED {car.get_actor_label()} loc={car.get_actor_location()}")
            if state["veh_entered"] and not state["veh_exited"] and state["t"] >= 2.2:
                state["veh_exited"] = True
                if car:
                    mv = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
                    if mv:
                        mv.set_throttle_input(0.0)
                        mv.set_brake_input(1.0)
                        mv.set_handbrake_input(True)
                    cloc = car.get_actor_location()
                    cright = unreal.MathLibrary.get_right_vector(car.get_actor_rotation())
                    exit_loc = unreal.Vector(cloc.x - cright.x * 230.0, cloc.y - cright.y * 230.0, cloc.z + 95.0)
                    pawn.set_actor_location(exit_loc, False, False)
                    pawn.set_actor_rotation(unreal.Rotator(0.0, car.get_actor_rotation().yaw, 0.0), False)
                    pawn.set_actor_hidden_in_game(False)
                    pc.possess(pawn)
                    pc.set_control_rotation(unreal.Rotator(pitch=-10.0, yaw=car.get_actor_rotation().yaw + 145.0, roll=0.0))
                    if sa:
                        sa.set_editor_property("target_arm_length", 260.0)
                    state["log"].append(f"VEHICLE_EXITED pawn_loc={pawn.get_actor_location()} controlled={pc.get_controlled_pawn().get_actor_label()}")
            if state["veh_exited"] and not state["veh_shot"] and state["t"] >= 3.2:
                state["veh_shot"] = True
                unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/05_m002_nach_fahrzeug.png")
                # Also verify all components still visible & animated
                comps_ok = sum(1 for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_anim_instance() is not None)
                state["log"].append(f"SHOT_05_AFTER_VEH anim_comps={comps_ok}")
            if state["t"] >= 5.0:
                state["log"].append("ALL_PHASES_DONE")
                finish()
    except Exception as e:
        state["log"].append(f"ERR: {e}")
        finish()

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
print("Motion test registered!")
