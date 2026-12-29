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
            state["pc"] = unreal.GameplayStatics.get_player_controller(gw, 0)
            state["pawn"] = unreal.GameplayStatics.get_player_pawn(gw, 0)
            src = (19500.0, 17000.0, 445.0)
            dst = (13230.0, 13162.0, 240.0)
            rot = look_at_rot(src, dst)
            if state["pawn"]:
                state["pawn"].set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, -10.0, rot.yaw))
            state["step"] = 2
            state["wait"] = 40
            return
        if step == 2:
            unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, os.path.join(SHOT_DIR, "05_schlossteich_seeboden_spieler.png"))
            state["log"].append("Shot 05 ok")
            state["step"] = 3
            state["wait"] = 20
            return
        if step == 3:
            src = (22800.0, 19800.0, 1650.0)
            dst = (12800.0, 12800.0, 250.0)
            rot = look_at_rot(src, dst)
            p = state["pawn"]
            if p:
                cmc = p.get_component_by_class(unreal.CharacterMovementComponent)
                if cmc: cmc.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
                p.set_actor_hidden_in_game(True)
                p.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, rot.pitch, rot.yaw))
            state["step"] = 4
            state["wait"] = 35
            return
        if step == 4:
            unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, os.path.join(SHOT_DIR, "06_schlossteich_seeboden_uebersicht.png"))
            state["log"].append("Shot 06 ok")
            state["step"] = 5
            state["wait"] = 20
            return
        if step == 5:
            finish("ok")
    except Exception:
        import traceback
        state["log"].append(traceback.format_exc())
        finish("error")

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
