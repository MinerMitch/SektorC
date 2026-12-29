import unreal, os, json, math

SHOT_DIR = "C:/Users/heini/ge141_shots"
DONE_FILE = os.path.join(SHOT_DIR, "done.json")
os.makedirs(SHOT_DIR, exist_ok=True)
if os.path.exists(DONE_FILE):
    os.remove(DONE_FILE)

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)

def look_at_rot(src, dst):
    dx = dst[0] - src[0]
    dy = dst[1] - src[1]
    dz = dst[2] - src[2]
    yaw = math.degrees(math.atan2(dy, dx))
    dist_xy = math.hypot(dx, dy)
    pitch = math.degrees(math.atan2(dz, max(dist_xy, 1.0)))
    return unreal.Rotator(0.0, pitch, yaw)

state = {
    "step": 0,
    "wait": 0,
    "handle": None,
    "log": [],
    "player_pawn": None,
    "pc": None,
    "car_actor": None,
}

def finish(status="ok"):
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    try:
        if les.is_in_play_in_editor():
            les.editor_request_end_play()
    except Exception as e:
        state["log"].append(f"end_play_err: {e}")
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
                state["log"].append("Requested begin play")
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
                    state["log"].append("Set time_of_day=13.5 (13:30)")
                    break
            pc = unreal.GameplayStatics.get_player_controller(gw, 0)
            pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
            state["pc"] = pc
            state["player_pawn"] = pawn
            for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Pawn):
                if 'Auto_Salzstrasse37' in a.get_actor_label() or 'SportsCar' in a.get_class().get_name():
                    state["car_actor"] = a
                    break

            # Spot 1: Player m_002 at Schlossteich Promenade looking over Schlossteich
            src = (19500.0, 17000.0, 445.0)
            dst = (13230.0, 13162.0, 260.0)
            rot = look_at_rot(src, dst)
            if pawn:
                pawn.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if pc:
                pc.set_control_rotation(unreal.Rotator(0.0, -8.0, rot.yaw))
            state["step"] = 2
            state["wait"] = 35
            return

        if step == 2:
            out1 = os.path.join(SHOT_DIR, "01_schlossteich_spieler.png")
            unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out1)
            state["log"].append("Shot 1 ok")
            state["step"] = 3
            state["wait"] = 20
            return

        if step == 3:
            # Spot 2: Wide overview of Schlossteich
            pawn = state["player_pawn"]
            pc = state["pc"]
            src = (22800.0, 19800.0, 1650.0)
            dst = (12800.0, 12800.0, 250.0)
            rot = look_at_rot(src, dst)
            if pawn:
                cmc = pawn.get_component_by_class(unreal.CharacterMovementComponent)
                if cmc:
                    cmc.set_movement_mode(unreal.MovementMode.MOVE_FLYING)
                pawn.set_actor_hidden_in_game(True)
                pawn.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if pc:
                pc.set_control_rotation(unreal.Rotator(0.0, rot.pitch, rot.yaw))
            state["step"] = 4
            state["wait"] = 30
            return

        if step == 4:
            out2 = os.path.join(SHOT_DIR, "02_schlossteich_uebersicht.png")
            unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out2)
            state["log"].append("Shot 2 ok")
            state["step"] = 5
            state["wait"] = 20
            return

        if step == 5:
            # Spot 3: Player m_002 on pedestrian bridge over Chemnitz-Fluss
            pc = state["pc"]
            pawn = state["player_pawn"]
            src = (27858.0, -3227.0, 440.0)
            dst = (32172.0, -4166.0, 280.0)
            rot = look_at_rot(src, dst)
            if pawn:
                pawn.set_actor_hidden_in_game(False)
                cmc = pawn.get_component_by_class(unreal.CharacterMovementComponent)
                if cmc:
                    cmc.set_movement_mode(unreal.MovementMode.MOVE_WALKING)
                pawn.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
            if pc:
                pc.set_control_rotation(unreal.Rotator(0.0, -14.0, rot.yaw))
            state["step"] = 6
            state["wait"] = 35
            return

        if step == 6:
            out3 = os.path.join(SHOT_DIR, "03_chemnitz_fluss_spieler.png")
            unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out3)
            state["log"].append("Shot 3 ok")
            state["step"] = 7
            state["wait"] = 20
            return

        if step == 7:
            # Spot 4: Driver view ON stone bridge over Chemnitz-Fluss, angled slightly so both clear roadway and river water are visible!
            pc = state["pc"]
            car = state["car_actor"]
            src = (32172.0, -4300.0, 445.0)
            dst = (32172.0, -3200.0, 405.0)
            rot = look_at_rot(src, dst)
            if car and pc:
                car.set_actor_location_and_rotation(unreal.Vector(*src), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
                pc.possess(car)
                # Drive forward briefly so vehicle is live & verify free bridge roadway
                vmc = car.get_component_by_class(unreal.ChaosWheeledVehicleMovementComponent)
                if vmc:
                    vmc.set_throttle_input(0.55)
                    state["log"].append("Applied throttle 0.55 on bridge")
                pc.set_control_rotation(unreal.Rotator(0.0, -16.0, rot.yaw - 35.0))
            state["step"] = 8
            state["wait"] = 30
            return

        if step == 8:
            car = state["car_actor"]
            if car:
                vel = car.get_velocity().length() * 0.036
                state["log"].append(f"Car speed on bridge: {vel:.1f} km/h")
            out4 = os.path.join(SHOT_DIR, "04_bruecke_fahrer_wasser.png")
            unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, out4)
            state["log"].append("Shot 4 ok")
            state["step"] = 9
            state["wait"] = 20
            return

        if step == 9:
            finish("ok")
            return

    except Exception as e:
        import traceback
        state["log"].append("ERROR: " + traceback.format_exc())
        finish("error")

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
