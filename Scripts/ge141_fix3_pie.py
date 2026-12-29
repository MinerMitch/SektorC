import unreal, os, json, math, traceback

SHOT_DIR = "C:/Users/heini/ge141_shots"
os.makedirs(SHOT_DIR, exist_ok=True)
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
    try:
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
            state["handle"] = None
    finally:
        try:
            if hasattr(unreal, "unregister_tick_callbacks_for_module"):
                cnt = unreal.unregister_tick_callbacks_for_module("__main__")
                state["log"].append(f"UNREGISTERED_IN_FINISH={cnt}")
        except Exception:
            pass
        try:
            if les.is_in_play_in_editor():
                les.editor_request_end_play()
        except Exception:
            pass
        os.makedirs(SHOT_DIR, exist_ok=True)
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

            # Shot 13: m_002 knee-deep in Schlossteich shallow water -> strong wave distortion + rich water
            src = (18740.0, 17000.0, 305.0)
            dst = (18100.0, 16500.0, 260.0)
            rot = look_at_rot(src, dst)
            if pawn:
                pawn.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if pc:
                pc.set_control_rotation(unreal.Rotator(0.0, -30.0, rot.yaw - 15.0))
            state["step"] = 2
            state["wait"] = 45
            return
        if step == 2:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "13_schlossteich_refraction_stark.png"))
            state["log"].append("Shot 13 ok")
            state["step"] = 3
            state["wait"] = 45
            return
        if step == 3:
            # Shot 14: Flat-angle overview of Schlossteich -> verify tiling stripes are gone
            src = (19500.0, 17000.0, 445.0)
            dst = (13230.0, 13162.0, 260.0)
            rot = look_at_rot(src, dst)
            if state["pawn"]:
                state["pawn"].set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, -10.0, rot.yaw))
            state["step"] = 4
            state["wait"] = 45
            return
        if step == 4:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "14_schlossteich_uebersicht_ohne_kacheln.png"))
            state["log"].append("Shot 14 ok")
            state["step"] = 5
            state["wait"] = 45
            return
        if step == 5:
            # Shot 15: Pedestrian bridge over Chemnitz river -> 100% level waterline to both banks, no gray edge, visible distortion
            src = (28020.0, -2950.0, 565.0)
            dst = (28450.0, -3700.0, 300.0)
            rot = look_at_rot(src, dst)
            if state["pawn"]:
                state["pawn"].set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, -22.0, rot.yaw))
            state["step"] = 6
            state["wait"] = 45
            return
        if step == 6:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "15_fluss_chemnitz_eben_ohne_rand.png"))
            state["log"].append("Shot 15 ok")
            state["step"] = 7
            state["wait"] = 35
            return
        if step == 7:
            finish("ok")
    except Exception:
        state["log"].append(traceback.format_exc())
        finish("error")

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)

