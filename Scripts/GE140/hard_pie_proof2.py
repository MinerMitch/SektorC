
import unreal, os, math

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not les.is_in_play_in_editor():
    les.editor_request_begin_play()

OUT_DIR = r"C:\Users\heini\ge140_proof_shots"
os.makedirs(OUT_DIR, exist_ok=True)
LOG = r"C:\Users\heini\ge140_proof2.txt"
if os.path.exists(LOG): os.remove(LOG)

def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(m + "\n")

state = {
    "phase": 0,
    "t": 0.0,
    "handle": None,
    "yaw_init": None,
    "yaw_fwd": None,
    "yaw_left": None,
    "strides": [],
    "thigh_diffs": [],
    "shot10_done": False,
    "shot11_done": False,
    "base_fwd": None,
    "base_right": None,
}

def set_daylight_and_clean(w):
    # Set daylight ~13:30 and disable splines
    unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
    unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Collision 0")
    for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
        nm = a.get_name()
        if "Ultra_Dynamic_Sky" in nm or "UDS" in nm:
            for p in ["TimeOfDay", "time_of_day"]:
                try:
                    a.set_editor_property(p, 1350.0)
                except Exception:
                    pass
    for dl in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.DirectionalLight):
        dl.set_actor_rotation(unreal.Rotator(-52.0, -140.0, 0.0), False)

def get_leg_metrics(pawn):
    body = None
    for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
        if c.get_name() == "M002_Bottom":
            body = c
            break
    if not body:
        body = pawn.mesh
    fl = body.get_socket_location("foot_l")
    fr = body.get_socket_location("foot_r")
    fwd = pawn.get_actor_forward_vector()
    # Stride along actor forward axis (signed)
    diff = fl - fr
    stride_fwd = abs(diff.x * fwd.x + diff.y * fwd.y)
    # 3D horizontal foot distance
    foot_dist = math.hypot(diff.x, diff.y)
    tl = body.get_socket_rotation("thigh_l")
    tr = body.get_socket_rotation("thigh_r")
    thigh_diff = abs(tl.pitch - tr.pitch)
    return stride_fwd, foot_dist, thigh_diff, tl.pitch, tr.pitch

def angle_delta(a, b):
    d = (a - b + 180.0) % 360.0 - 180.0
    return d

def tick(dt):
    try:
        state["t"] += dt
        w = unreal.EditorLevelLibrary.get_game_world()
        if not w:
            if state["t"] > 15.0:
                log("ERR: timeout waiting for PIE world")
                unreal.unregister_slate_post_tick_callback(state["handle"])
            return
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        pawn = pc.get_controlled_pawn() if pc else None
        if not pawn:
            return

        # Phase 0: Setup daylight, open road position, side-angled camera
        if state["phase"] == 0:
            set_daylight_and_clean(w)
            # Place on Salzstrasse center (same spot as before, clear asphalt)
            start_loc = unreal.Vector(-16600.0, -7215.0, 2040.0)
            # Find ground via line trace
            hit = unreal.SystemLibrary.line_trace_single(
                w,
                unreal.Vector(start_loc.x, start_loc.y, start_loc.z + 400.0),
                unreal.Vector(start_loc.x, start_loc.y, start_loc.z - 600.0),
                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                False, [pawn], unreal.DrawDebugTrace.NONE, True
            )
            if hit:
                # hit_impact_point
                pt = hit.to_tuple()[4]
                start_loc = unreal.Vector(pt.x, pt.y, pt.z + 96.0)
            pawn.set_actor_location(start_loc, False, True)
            pawn.set_actor_rotation(unreal.Rotator(0.0, -30.6, 0.0), False)
            # Camera slightly to the side-back so we clearly see full stride AND hair
            pc.set_control_rotation(unreal.Rotator(-14.0, -85.0, 0.0))
            cmc = pawn.character_movement
            log(f"INIT_CMC rot_rate={cmc.rotation_rate} orient={cmc.orient_rotation_to_movement} use_ctrl_yaw={pawn.use_controller_rotation_yaw} max_walk={cmc.max_walk_speed}")
            state["yaw_init"] = pawn.get_actor_rotation().yaw
            # Direction vectors for test
            rad = math.radians(-30.6)
            state["base_fwd"] = unreal.Vector(math.cos(rad), math.sin(rad), 0.0)
            state["base_right"] = unreal.Vector(-math.sin(rad), math.cos(rad), 0.0)
            log(f"INIT_YAW={state['yaw_init']:.1f}")
            state["phase"] = 1
            state["t"] = 0.0
            return

        # Phase 1: Run forward along road, sample leg stride & capture 10_standard_bewegung_schritt.png at big stride
        if state["phase"] == 1:
            pawn.add_movement_input(state["base_fwd"], 1.0, True)
            if state["t"] >= 0.45:
                s_fwd, f_dist, t_diff, tlp, trp = get_leg_metrics(pawn)
                spd = pawn.get_velocity().length()
                state["strides"].append((round(state["t"], 2), round(s_fwd, 1), round(f_dist, 1), round(t_diff, 1), round(tlp, 1), round(trp, 1)))
                if not state["shot10_done"] and spd > 300.0 and s_fwd >= 38.0:
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(OUT_DIR, "10_standard_bewegung_schritt.png"))
                    log(f"SHOT_10_CAPTURED t={state['t']:.2f} spd={spd:.1f} stride_fwd={s_fwd:.1f}cm foot_dist={f_dist:.1f}cm thigh_diff={t_diff:.1f}deg (tl={tlp:.1f}, tr={trp:.1f})")
                    state["shot10_done"] = True
            if state["t"] >= 1.7:
                if not state["shot10_done"]:
                    s_fwd, f_dist, t_diff, tlp, trp = get_leg_metrics(pawn)
                    spd = pawn.get_velocity().length()
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(OUT_DIR, "10_standard_bewegung_schritt.png"))
                    log(f"SHOT_10_FALLBACK t={state['t']:.2f} spd={spd:.1f} stride_fwd={s_fwd:.1f}cm foot_dist={f_dist:.1f}cm thigh_diff={t_diff:.1f}deg")
                    state["shot10_done"] = True
                s_vals = [x[1] for x in state["strides"]]
                td_vals = [x[3] for x in state["strides"]]
                log(f"LEG_PROOF samples={len(s_vals)} stride_min={min(s_vals):.1f}cm stride_max={max(s_vals):.1f}cm swing_range={max(s_vals)-min(s_vals):.1f}cm max_thigh_diff={max(td_vals):.1f}deg")
                state["yaw_fwd"] = pawn.get_actor_rotation().yaw
                log(f"YAW_AFTER_FWD={state['yaw_fwd']:.1f}")
                # Switch camera behind character for turn-left & turn-back proof
                pc.set_control_rotation(unreal.Rotator(-14.0, -30.6, 0.0))
                state["phase"] = 2
                state["t"] = 0.0
            return

        # Phase 2: Move LEFT (-base_right) for 0.9s -> measure -90 deg turn
        if state["phase"] == 2:
            left_dir = unreal.Vector(-state["base_right"].x, -state["base_right"].y, 0.0)
            pawn.add_movement_input(left_dir, 1.0, True)
            if state["t"] >= 0.9:
                state["yaw_left"] = pawn.get_actor_rotation().yaw
                d_left = angle_delta(state["yaw_left"], state["yaw_fwd"])
                log(f"YAW_AFTER_LEFT={state['yaw_left']:.1f} delta_from_fwd={d_left:.1f}deg")
                state["phase"] = 3
                state["t"] = 0.0
            return

        # Phase 3: Move BACKWARD (-base_fwd, toward camera!) -> 180 deg turn + capture 11_standard_drehung_zurueck.png mid-stride
        if state["phase"] == 3:
            bwd_dir = unreal.Vector(-state["base_fwd"].x, -state["base_fwd"].y, 0.0)
            pawn.add_movement_input(bwd_dir, 1.0, True)
            if state["t"] >= 0.65 and not state["shot11_done"]:
                s_fwd, f_dist, t_diff, tlp, trp = get_leg_metrics(pawn)
                cur_yaw = pawn.get_actor_rotation().yaw
                d_start = abs(angle_delta(cur_yaw, state["yaw_init"]))
                spd = pawn.get_velocity().length()
                if d_start >= 165.0 and (s_fwd >= 30.0 or state["t"] >= 1.2):
                    unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(OUT_DIR, "11_standard_drehung_zurueck.png"))
                    log(f"SHOT_11_TURN_BACK t={state['t']:.2f} yaw={cur_yaw:.1f} delta_from_start={d_start:.1f}deg spd={spd:.1f} stride_fwd={s_fwd:.1f}cm")
                    state["shot11_done"] = True
            if state["shot11_done"] and state["t"] >= 1.5:
                log("PROOF_COMPLETE")
                unreal.unregister_slate_post_tick_callback(state["handle"])
                les.editor_request_end_play()
            elif state["t"] >= 2.2:
                log("PROOF_COMPLETE_TIMEOUT")
                unreal.unregister_slate_post_tick_callback(state["handle"])
                les.editor_request_end_play()
            return
    except Exception as e:
        log("ERR: " + str(e))
        if state["handle"]:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        les.editor_request_end_play()

state["handle"] = unreal.register_slate_post_tick_callback(tick)
print("PROOF2_STARTED")
