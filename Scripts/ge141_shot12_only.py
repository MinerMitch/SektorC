import unreal, os, json, math

SHOT_DIR = "C:/Users/heini/ge141_shots"
DONE_FILE = os.path.join(SHOT_DIR, "done.json")
if os.path.exists(DONE_FILE):
    os.remove(DONE_FILE)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def look_at_rot(src, dst):
    dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    pitch = math.degrees(math.atan2(dz, max(math.hypot(dx, dy), 1.0)))
    return unreal.Rotator(0.0, pitch, yaw)

state = {"step": 0, "wait": 0, "handle": None, "log": []}

def finish(status="ok"):
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    try:
        if les.is_in_play_in_editor():
            les.editor_request_end_play()
    except Exception:
        pass
    with open(DONE_FILE, "w", encoding="utf-8") as f:
        json.dump({"status": status, "log": state["log"]}, f, indent=2)

def on_tick(delta):
    try:
        if state["wait"] > 0:
            state["wait"] -= 1
            return
        step = state["step"]
        if step == 0:
            if not les.is_in_play_in_editor():
                les.editor_request_begin_play()
            state["step"] = 1
            state["wait"] = 45
            return
        gw = ues.get_game_world()
        if gw is None:
            state["wait"] = 15
            return
        if step == 1:
            for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor):
                if a.get_actor_label() == 'SektorC_DayNightManager' or a.get_class().get_name() == 'SektorCDayNightManager':
                    a.set_time_of_day(13.5)
                    break
            pc = unreal.GameplayStatics.get_player_controller(gw, 0)
            pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
            unreal.SystemLibrary.execute_console_command(gw, "ShowFlag.Splines 0", pc)
            # Bridge & Chemnitz river (proven exact coordinates from Shot 12 in Cell 7, shifted slightly left onto the bridge deck so tree doesn't cover river)
            src = (28020.0, -2950.0, 565.0)
            dst = (28450.0, -3700.0, 300.0)
            rot = look_at_rot(src, dst)
            if pawn:
                pawn.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if pc:
                pc.set_control_rotation(unreal.Rotator(0.0, -22.0, rot.yaw))
            state["step"] = 2
            state["wait"] = 45
            return
        if step == 2:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "12_fluss_chemnitz_satt_refraction.png"))
            state["log"].append("Shot 12 ok")
            state["step"] = 3
            state["wait"] = 35
            return
        if step == 3:
            finish("ok")
    except Exception:
        import traceback
        state["log"].append(traceback.format_exc())
        finish("error")

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
