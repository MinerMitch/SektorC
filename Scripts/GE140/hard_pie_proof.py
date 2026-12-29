
import unreal, os, math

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

# Find visible M002_Bottom component to measure real leg bone positions!
bottom_comp = None
for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
    if "Bottom" in c.get_name():
        bottom_comp = c
        break

ps = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart)[0]
ps_loc = ps.get_actor_location()
ps_yaw = ps.get_actor_rotation().yaw
fwd = unreal.MathLibrary.get_forward_vector(unreal.Rotator(pitch=0.0, yaw=ps_yaw, roll=0.0))
right = unreal.MathLibrary.get_right_vector(unreal.Rotator(pitch=0.0, yaw=ps_yaw, roll=0.0))
left = unreal.Vector(-right.x, -right.y, 0.0)
back = unreal.Vector(-fwd.x, -fwd.y, 0.0)

# Place on center of open Salzstrasse asphalt (+right * 420)
road_loc = unreal.Vector(ps_loc.x + right.x * 420.0, ps_loc.y + right.y * 420.0, ps_loc.z + 5.0)
pawn.set_actor_location(road_loc, False, False)
pawn.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=ps_yaw, roll=0.0), False)

# Side camera so leg stride (front leg vs back leg) is unmistakably visible!
pc.set_control_rotation(unreal.Rotator(pitch=-10.0, yaw=ps_yaw - 72.0, roll=0.0))
if sa:
    sa.set_editor_property("target_arm_length", 300.0)

log = [
    f"INIT_CMC rot_rate={cmc.get_editor_property('rotation_rate')} orient={cmc.get_editor_property('orient_rotation_to_movement')} use_ctrl_yaw={pawn.get_editor_property('use_controller_rotation_yaw')}",
    f"INIT_YAW={pawn.get_actor_rotation().yaw:.1f}"
]

state = {
    "phase": "fwd_run",
    "t": 0.0,
    "strides": [],
    "thigh_diffs": [],
    "shot10": False,
    "yaw_fwd": ps_yaw,
    "yaw_left": None,
    "yaw_back": None,
    "shot11": False,
    "h": None,
    "log": log
}

def done():
    if state["h"]:
        unreal.unregister_slate_post_tick_callback(state["h"])
        state["h"] = None
    with open("D:/SektorC/Scripts/GE140/rb_proof_log.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(state["log"]))

def measure_legs():
    if not bottom_comp:
        return 0.0, 0.0
    fl = bottom_comp.get_socket_location("foot_l")
    fr = bottom_comp.get_socket_location("foot_r")
    tl = bottom_comp.get_socket_rotation("thigh_l")
    tr = bottom_comp.get_socket_rotation("thigh_r")
    afwd = pawn.get_actor_forward_vector()
    # Signed stride along actor forward direction
    dx, dy = fl.x - fr.x, fl.y - fr.y
    stride_fwd = dx * afwd.x + dy * afwd.y
    tdiff = abs(unreal.MathLibrary.normalized_delta_rotator(tl, tr).pitch) + abs(unreal.MathLibrary.normalized_delta_rotator(tl, tr).roll)
    return stride_fwd, tdiff

def tick(dt):
    try:
        state["t"] += dt
        ph = state["phase"]

        if ph == "fwd_run":
            pawn.add_movement_input(fwd, 1.0)
            spd = pawn.get_velocity().length()
            stride, tdiff = measure_legs()
            if state["t"] >= 0.4:
                state["strides"].append(stride)
                state["thigh_diffs"].append(tdiff)
            # Capture shot 10 right at peak stride (|stride| > 35 cm) so legs are clearly apart!
            if not state["shot10"] and state["t"] >= 0.65 and abs(stride) > 35.0:
                state["shot10"] = True
                unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/10_standard_bewegung_schritt.png")
                state["log"].append(f"SHOT_10_STRIDE t={state['t']:.2f} spd={spd:.1f} stride_cm={stride:.1f} thigh_diff_deg={tdiff:.1f}")
            if state["t"] >= 2.0:
                if not state["shot10"]:
                    state["shot10"] = True
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/10_standard_bewegung_schritt.png")
                    state["log"].append(f"SHOT_10_FALLBACK spd={spd:.1f} stride_cm={stride:.1f}")
                smin = min(state["strides"]) if state["strides"] else 0.0
                smax = max(state["strides"]) if state["strides"] else 0.0
                tmax = max(state["thigh_diffs"]) if state["thigh_diffs"] else 0.0
                state["yaw_fwd"] = pawn.get_actor_rotation().yaw
                state["log"].append(f"LEG_PROOF samples={len(state['strides'])} stride_min={smin:.1f}cm stride_max={smax:.1f}cm swing_range={smax - smin:.1f}cm max_thigh_diff={tmax:.1f}deg")
                state["log"].append(f"YAW_AFTER_FWD={state['yaw_fwd']:.1f}")
                state["phase"] = "turn_left"
                state["t"] = 0.0

        elif ph == "turn_left":
            # Move left (relative to road forward) and verify actor rotates ~90 deg!
            pawn.add_movement_input(left, 1.0)
            if state["t"] >= 0.8:
                state["yaw_left"] = pawn.get_actor_rotation().yaw
                d_left = unreal.MathLibrary.normalized_delta_rotator(unreal.Rotator(pitch=0.0, yaw=state["yaw_left"], roll=0.0), unreal.Rotator(pitch=0.0, yaw=state["yaw_fwd"], roll=0.0)).yaw
                state["log"].append(f"YAW_AFTER_LEFT={state['yaw_left']:.1f} delta_from_fwd={d_left:.1f}deg")
                # Reposition cleanly on road center and set camera behind ps_yaw looking forward, then run BACKWARDS towards camera!
                pawn.set_actor_location(road_loc, False, False)
                pawn.set_actor_rotation(unreal.Rotator(pitch=0.0, yaw=ps_yaw, roll=0.0), False)
                pc.set_control_rotation(unreal.Rotator(pitch=-12.0, yaw=ps_yaw, roll=0.0))
                if sa:
                    sa.set_editor_property("target_arm_length", 310.0)
                state["phase"] = "turn_back"
                state["t"] = 0.0

        elif ph == "turn_back":
            # Run backwards (towards the camera!) -> character MUST turn around ~180 deg facing the camera!
            pawn.add_movement_input(back, 1.0)
            cur_yaw = pawn.get_actor_rotation().yaw
            d_back = abs(unreal.MathLibrary.normalized_delta_rotator(unreal.Rotator(pitch=0.0, yaw=cur_yaw, roll=0.0), unreal.Rotator(pitch=0.0, yaw=ps_yaw, roll=0.0)).yaw)
            if not state["shot11"] and state["t"] >= 0.85 and d_back > 150.0:
                state["shot11"] = True
                state["yaw_back"] = cur_yaw
                unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/11_standard_drehung_zurueck.png")
                state["log"].append(f"SHOT_11_TURN_BACK t={state['t']:.2f} yaw={cur_yaw:.1f} delta_from_start={d_back:.1f}deg spd={pawn.get_velocity().length():.1f}")
            if state["t"] >= 2.2:
                if not state["shot11"]:
                    state["shot11"] = True
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/11_standard_drehung_zurueck.png")
                    state["log"].append(f"SHOT_11_FALLBACK yaw={cur_yaw:.1f} delta={d_back:.1f}deg")
                state["phase"] = "flush"
                state["t"] = 0.0

        elif ph == "flush":
            if state["t"] >= 1.5:
                state["log"].append("PROOF_COMPLETE")
                done()
    except Exception as e:
        state["log"].append(f"ERR: {e}")
        done()

state["h"] = unreal.register_slate_post_tick_callback(tick)
print("Hard PIE proof registered!")
