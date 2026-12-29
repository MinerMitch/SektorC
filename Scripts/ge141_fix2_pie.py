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

state = {"step": 0, "wait": 0, "handle": None, "log": [], "pawn": None, "pc": None}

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
                    state["log"].append("Set 13:30")
                    break
            pc = unreal.GameplayStatics.get_player_controller(gw, 0)
            pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
            state["pc"] = pc
            state["pawn"] = pawn
            unreal.SystemLibrary.execute_console_command(gw, "ShowFlag.Splines 0", pc)

            # Shot 10: Close-up at Schlossteich shore with player knee-deep in water -> rich color + clear IOR=1.33 wave refraction on legs & shore!
            src = (19030.0, 17000.0, 345.0)
            dst = (18200.0, 16600.0, 260.0)
            rot = look_at_rot(src, dst)
            if pawn:
                pawn.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if pc:
                pc.set_control_rotation(unreal.Rotator(0.0, -26.0, rot.yaw - 18.0))
            state["step"] = 2
            state["wait"] = 45
            return
        if step == 2:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "10_schlossteich_satt_refraction.png"))
            state["log"].append("Shot 10 ok")
            state["step"] = 3
            state["wait"] = 25
            return
        if step == 3:
            # Shot 11: Player standing on Schlossteich shore looking across the whole lake (rich, believable water with sky reflections & dark lakebed)
            src = (19500.0, 17000.0, 445.0)
            dst = (13230.0, 13162.0, 260.0)
            rot = look_at_rot(src, dst)
            if state["pawn"]:
                state["pawn"].set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, -10.0, rot.yaw))
            state["step"] = 4
            state["wait"] = 40
            return
        if step == 4:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "11_schlossteich_uebersicht.png"))
            state["log"].append("Shot 11 ok")
            state["step"] = 5
            state["wait"] = 25
            return
        if step == 5:
            # Shot 12: Close-up at Chemnitz river at the straightened pedestrian bridge (full water level, rich flowing water + refraction at banks/bridge)
            src = (27858.0, -3227.0, 445.0)
            dst = (32172.0, -4166.0, 290.0)
            rot = look_at_rot(src, dst)
            if state["pawn"]:
                state["pawn"].set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, -20.0, rot.yaw))
            state["step"] = 6
            state["wait"] = 40
            return
        if step == 6:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "12_fluss_chemnitz_satt_refraction.png"))
            state["log"].append("Shot 12 ok")
            state["step"] = 7
            state["wait"] = 20
            return
        if step == 7:
            finish("ok")
    except Exception:
        import traceback
        state["log"].append(traceback.format_exc())
        finish("error")

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)

