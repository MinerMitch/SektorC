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
            # Daylight 13:30 + disable splines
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

            # Shot 07: m_002 standing knee-deep in shallow water at Schlossteich east shore!
            # Remember shoreline profile at Y=17000: X=19000 -> Z_ground=251.1, Water=308.0 (57 cm water depth = knee-deep!)
            # Capsule half-height ~88 cm -> actor Z = 251 + 88 = 339 -> knees/shins clearly submerged under Z=308!
            src = (19030.0, 17000.0, 345.0)
            dst = (18200.0, 16600.0, 260.0)
            rot = look_at_rot(src, dst)
            if pawn:
                pawn.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if pc:
                # Angle camera downward toward player's legs & shoreline underwater
                pc.set_control_rotation(unreal.Rotator(0.0, -28.0, rot.yaw - 18.0))
            state["step"] = 2
            state["wait"] = 45
            return
        if step == 2:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "07_schlossteich_refraction.png"))
            state["log"].append("Shot 07 ok")
            state["step"] = 3
            state["wait"] = 25
            return
        if step == 3:
            # Shot 08: Close-up bank view of Chemnitz-Fluss (just east of pedestrian bridge along the river channel)
            # Pedestrian bridge is at (27858, -3227, 336), Stone bridge at (32172, -4166, 419)
            # River flows roughly along (27858, -3227) -> (32172, -4166). Bank just south/north of channel:
            src = (29600.0, -3200.0, 420.0)
            dst = (30500.0, -3900.0, 260.0)
            rot = look_at_rot(src, dst)
            if state["pawn"]:
                state["pawn"].set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, -24.0, rot.yaw))
            state["step"] = 4
            state["wait"] = 40
            return
        if step == 4:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "08_fluss_chemnitz_nah.png"))
            state["log"].append("Shot 08 ok")
            state["step"] = 5
            state["wait"] = 25
            return
        if step == 5:
            # Shot 09: Pedestrian bridge over Chemnitz-Fluss looking downriver towards stone bridge (direct comparison to Shot 03!)
            src = (27858.0, -3227.0, 440.0)
            dst = (32172.0, -4166.0, 270.0)
            rot = look_at_rot(src, dst)
            if state["pawn"]:
                state["pawn"].set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if state["pc"]:
                state["pc"].set_control_rotation(unreal.Rotator(0.0, -18.0, rot.yaw))
            state["step"] = 6
            state["wait"] = 40
            return
        if step == 6:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, os.path.join(SHOT_DIR, "09_fluss_chemnitz_bruecke.png"))
            state["log"].append("Shot 09 ok")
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
