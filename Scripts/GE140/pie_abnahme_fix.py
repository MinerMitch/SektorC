
import unreal, os

os.makedirs("D:/SektorC/Scripts/GE140/shots", exist_ok=True)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
assert w, "No game world!"
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
cmc = pawn.character_movement

# Set 13:30 daylight & ShowFlag.Splines 0
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "SektorC_DayNightManager" or "DayNight" in a.get_class().get_name():
        try:
            a.set_time_of_day(13.5)
        except Exception:
            pass
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0", pc)

# Verify all grooms & bindings in live PIE!
log = []
for comp in pawn.get_components_by_class(unreal.GroomComponent):
    ga = comp.get_editor_property("groom_asset")
    ba = comp.get_editor_property("binding_asset")
    log.append(f"PIE_GROOM {comp.get_name()}: groom={ga.get_name() if ga else None}, binding={ba.get_name() if ba else None}")

ps = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart)[0]
ps_loc = ps.get_actor_location()
ps_yaw = ps.get_actor_rotation().yaw

# Clear straight runs backwards along -fwd (open wide asphalt behind the cars!)
run_yaw = ps_yaw + 180.0
run_fwd = unreal.MathLibrary.get_forward_vector(unreal.Rotator(0.0, run_yaw, 0.0))
run_right = unreal.MathLibrary.get_right_vector(unreal.Rotator(0.0, run_yaw, 0.0))

state = {
    "phase": "shot06_prep",
    "t": 0.0,
    "walk_max": 0.0,
    "sprint_max": 0.0,
    "turn_yaw_delta": 0.0,
    "jump_triggered": False,
    "jump_shot": False,
    "ground_z": 0.0,
    "max_dz": 0.0,
    "landed": False,
    "h": None,
    "log": log
}

def done():
    if state["h"]:
        unreal.unregister_slate_post_tick_callback(state["h"])
        state["h"] = None
    with open("D:/SektorC/Scripts/GE140/fix_pie_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(state["log"]))

def tick(dt):
    try:
        state["t"] += dt
        ph = state["phase"]

        if ph == "shot06_prep":
            # Steep top-down close-up of hair/head from rear-above (the exact angle where hair previously floated!)
            pawn.set_actor_location(unreal.Vector(ps_loc.x, ps_loc.y, ps_loc.z + 2.0), False, False)
            pawn.set_actor_rotation(unreal.Rotator(0.0, ps_yaw, 0.0), False)
            pc.set_control_rotation(unreal.Rotator(pitch=-52.0, yaw=ps_yaw + 20.0, roll=0.0))
            if sa:
                sa.set_editor_property("target_arm_length", 135.0)
            state["phase"] = "shot06_take"
            state["t"] = 0.0

        elif ph == "shot06_take":
            if state["t"] >= 0.6:
                unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/06_haare_aufsicht_nah.png")
                state["log"].append("SHOT_06_AUFSICHT_NAH_TAKEN")
                state["phase"] = "shot07_prep"
                state["t"] = 0.0

        elif ph == "shot07_prep":
            if state["t"] >= 1.5:
                # Front / side close-up of face, hair, beard, mustache
                pc.set_control_rotation(unreal.Rotator(pitch=-8.0, yaw=ps_yaw + 145.0, roll=0.0))
                if sa:
                    sa.set_editor_property("target_arm_length", 155.0)
                state["phase"] = "shot07_take"
                state["t"] = 0.0

        elif ph == "shot07_take":
            if state["t"] >= 0.6:
                unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/07_haare_seite_vorne.png")
                state["log"].append("SHOT_07_SEITE_VORNE_TAKEN")
                state["phase"] = "walk_sprint_prep"
                state["t"] = 0.0

        elif ph == "walk_sprint_prep":
            if state["t"] >= 1.5:
                # Start on open asphalt straight behind start line, facing along open straight
                pawn.set_actor_location(unreal.Vector(ps_loc.x, ps_loc.y, ps_loc.z + 2.0), False, False)
                pawn.set_actor_rotation(unreal.Rotator(0.0, run_yaw, 0.0), False)
                # Side-3/4 view so full upright running stride & foot contact are clearly visible
                pc.set_control_rotation(unreal.Rotator(pitch=-10.0, yaw=run_yaw - 42.0, roll=0.0))
                if sa:
                    sa.set_editor_property("target_arm_length", 275.0)
                state["phase"] = "walk_sprint"
                state["t"] = 0.0

        elif ph == "walk_sprint":
            # 0.0 - 0.8s: Walk/Jog (500 cm/s)
            # 0.8 - 1.7s: Sprint (850 cm/s) -> capture 08_bewegung_walk_sprint.png at t=1.25s
            # 1.7 - 2.3s: Sharp turn (right vector) to test OrientRotationToMovement
            if state["t"] < 0.8:
                cmc.set_editor_property("max_walk_speed", 500.0)
                pawn.add_movement_input(run_fwd, 1.0)
                state["walk_max"] = max(state["walk_max"], pawn.get_velocity().length())
            elif state["t"] < 1.7:
                cmc.set_editor_property("max_walk_speed", 850.0)
                pawn.add_movement_input(run_fwd, 1.0)
                spd = pawn.get_velocity().length()
                state["sprint_max"] = max(state["sprint_max"], spd)
                if not state.get("shot08") and state["t"] >= 1.25 and spd > 650.0:
                    state["shot08"] = True
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/08_bewegung_walk_sprint.png")
                    state["log"].append(f"SHOT_08_WALK_SPRINT spd={spd:.1f} walk_max={state['walk_max']:.1f}")
            elif state["t"] < 2.3:
                cmc.set_editor_property("max_walk_speed", 500.0)
                pawn.add_movement_input(run_right, 1.0)
                dy = abs(unreal.MathLibrary.normalized_delta_rotator(pawn.get_actor_rotation(), unreal.Rotator(0.0, run_yaw, 0.0)).yaw)
                state["turn_yaw_delta"] = max(state["turn_yaw_delta"], dy)
            else:
                state["log"].append(f"MOTION_METRICS walk_max={state['walk_max']:.1f} sprint_max={state['sprint_max']:.1f} sharp_turn_deg={state['turn_yaw_delta']:.1f}")
                state["phase"] = "jump_prep"
                state["t"] = 0.0

        elif ph == "jump_prep":
            if state["t"] >= 1.2:
                # Reset to open asphalt straight for clean jump shot
                pawn.set_actor_location(unreal.Vector(ps_loc.x - run_fwd.x * 200.0, ps_loc.y - run_fwd.y * 200.0, ps_loc.z + 2.0), False, False)
                pawn.set_actor_rotation(unreal.Rotator(0.0, run_yaw, 0.0), False)
                pc.set_control_rotation(unreal.Rotator(pitch=-8.0, yaw=run_yaw - 50.0, roll=0.0))
                if sa:
                    sa.set_editor_property("target_arm_length", 285.0)
                cmc.set_editor_property("max_walk_speed", 500.0)
                state["phase"] = "jump"
                state["t"] = 0.0

        elif ph == "jump":
            pawn.add_movement_input(run_fwd, 1.0)
            if not state["jump_triggered"] and state["t"] >= 0.35:
                state["jump_triggered"] = True
                state["ground_z"] = pawn.get_actor_location().z
                pawn.jump()
            if state["jump_triggered"]:
                dz = pawn.get_actor_location().z - state["ground_z"]
                state["max_dz"] = max(state["max_dz"], dz)
                falling = cmc.is_falling()
                if not state["jump_shot"] and falling and state["t"] >= 0.62:
                    state["jump_shot"] = True
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/09_bewegung_jump.png")
                    state["log"].append(f"SHOT_09_JUMP dz={dz:.1f} falling={falling}")
                if state["jump_shot"] and not falling and state["t"] >= 1.0:
                    state["landed"] = True
                    state["log"].append(f"LANDED max_dz={state['max_dz']:.1f}")
                    state["phase"] = "wait_flush"
                    state["t"] = 0.0
            if state["t"] >= 3.0:
                state["log"].append(f"JUMP_DONE max_dz={state['max_dz']:.1f}")
                state["phase"] = "wait_flush"
                state["t"] = 0.0

        elif ph == "wait_flush":
            if state["t"] >= 1.5:
                state["log"].append("ALL_DONE")
                done()
    except Exception as e:
        state["log"].append(f"ERR: {e}")
        done()

state["h"] = unreal.register_slate_post_tick_callback(tick)
print("PIE Abnahme registered!")
