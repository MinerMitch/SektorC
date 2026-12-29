import unreal, os, json

shot_dir = r"C:Usersheinige141_shots"
os.makedirs(shot_dir, exist_ok=True)
done_file = os.path.join(shot_dir, "done.json")
if os.path.exists(done_file):
    os.remove(done_file)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

state = {"step": 0, "wait": 0, "handle": None, "log": []}

def get_pie_world():
    try:
        w = ues.get_game_world()
        if w:
            return w
    except Exception:
        pass
    return None

def trace_ground(world, x, y, z_start=1200.0, z_end=-500.0):
    hits = unreal.SystemLibrary.line_trace_multi(
        world,
        unreal.Vector(x, y, z_start),
        unreal.Vector(x, y, z_end),
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    for h in hits:
        t = h.to_tuple()
        loc = t[4]
        return float(loc.z)
    return 300.0

def move_player_and_cam(world, px, py, pz, yaw, pitch):
    pc = unreal.GameplayStatics.get_player_controller(world, 0)
    pawn = unreal.GameplayStatics.get_player_pawn(world, 0)
    if not pc or not pawn:
        return False
    pawn.set_actor_hidden_in_game(False)
    pawn.set_actor_location_and_rotation(
        unreal.Vector(px, py, pz),
        unreal.Rotator(0.0, yaw, 0.0),
        False, True
    )
    pc.set_control_rotation(unreal.Rotator(pitch, yaw, 0.0))
    return True

def finish(status):
    if state["handle"]:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    try:
        les.editor_request_end_play()
    except Exception:
        pass
    with open(done_file, "w") as f:
        json.dump({"status": status, "log": state["log"]}, f, indent=2)

def on_tick(delta):
    try:
        if state["wait"] > 0:
            state["wait"] -= 1
            return

        w = get_pie_world()
        if state["step"] == 0:
            if not w:
                return
            for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
                if "DayNight" in a.get_name() or "DayNight" in a.get_actor_label():
                    try:
                        a.set_editor_property("TimeOfDay", 13.5)
                        state["log"].append("Set 13:30")
                    except Exception:
                        pass
            unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0")
            state["step"] = 1
            state["wait"] = 45
            return

        if not w:
            return

        if state["step"] == 1:
            # Find exact knee-deep spot in Schlossteich (water surface Z ~ 315, ground Z ~ 255-275 -> water up to knees/thighs!)
            best_x, best_z = 18720.0, 265.0
            for x in range(18980, 18500, -25):
                gz = trace_ground(w, float(x), 17000.0)
                if 245.0 <= gz <= 278.0:
                    best_x, best_z = float(x), gz
                    break
            state["log"].append(f"Knee-deep spot: X={best_x}, groundZ={best_z}")
            # Put character standing in knee-deep water (capsule half-height ~ 90)
            move_player_and_cam(w, best_x, 17000.0, best_z + 92.0, 180.0, -32.0)
            state["step"] = 2
            state["wait"] = 40
            return

        if state["step"] == 2:
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, os.path.join(shot_dir, "10_schlossteich_satt_refraction.png"))
            state["log"].append("Shot 10 ok")
            state["step"] = 3
            state["wait"] = 25
            return

        if state["step"] == 3:
            # Shot 11: Overview of Schlossteich from east bank
            gz = trace_ground(w, 19300.0, 17000.0)
            move_player_and_cam(w, 19300.0, 17000.0, gz + 95.0, 180.0, -10.0)
            state["step"] = 4
            state["wait"] = 35
            return

        if state["step"] == 4:
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, os.path.join(shot_dir, "11_schlossteich_uebersicht.png"))
            state["log"].append("Shot 11 ok")
            state["step"] = 5
            state["wait"] = 25
            return

        if state["step"] == 5:
            # Shot 12: Clean view from the middle of the straightened pedestrian bridge looking directly onto the full flowing Chemnitz river (no tree blocking!)
            gz = trace_ground(w, 26000.0, 21900.0)
            move_player_and_cam(w, 26000.0, 21900.0, max(gz, 463.0) + 95.0, -25.0, -24.0)
            state["step"] = 6
            state["wait"] = 40
            return

        if state["step"] == 6:
            unreal.AutomationLibrary.take_high_res_screenshot(1600, 900, os.path.join(shot_dir, "12_fluss_chemnitz_satt_refraction.png"))
            state["log"].append("Shot 12 ok")
            state["step"] = 7
            state["wait"] = 20
            return

        if state["step"] == 7:
            finish("ok")
    except Exception as e:
        state["log"].append("ERR: " + str(e))
        finish("error")

if les.is_in_play_in_editor():
    les.editor_request_end_play()

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
les.editor_request_begin_play()()
print("PIE_STARTED_V3")

