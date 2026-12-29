import unreal, math, os, json

SHOT_DIR = "C:/Users/heini"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
unreal.SystemLibrary.execute_console_command(gw, "ShowFlag.Splines 0", pc)
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor):
    if "DayNight" in a.get_class().get_name():
        a.set_time_of_day(13.5)

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))
px = (-math.sin(yaw), math.cos(yaw))

def place(along, across, z, face_yaw, pitch):
    x = 27858 + ax[0]*along + px[0]*across
    y = -3227 + ax[1]*along + px[1]*across
    pawn.set_actor_location(unreal.Vector(x, y, z), False, True)
    pawn.set_actor_rotation(unreal.Rotator(0, 0, face_yaw), False)
    pc.set_control_rotation(unreal.Rotator(0, pitch, face_yaw))
    return x, y

state = {"n": 0, "step": 0, "handle": None}

def on_tick(dt):
    state["n"] += 1
    if state["n"] < 20:
        return
    if state["step"] == 0:
        # transition at negative end, looking along bridge toward positive path
        place(-760, 0, 555, 75.37, -12)
        state["step"] = 1
        state["n"] = 0
        return
    if state["step"] == 1:
        unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, SHOT_DIR + "/ge143_01.png")
        state["step"] = 2
        state["n"] = 0
        return
    if state["step"] == 2:
        # on bridge looking downriver
        # stone bridge direction is -px? earlier stone is along -px from bridge? 
        # shot 09 looked toward stone. Use direction toward stone (32172, -4166)
        x = 27858 + ax[0]*(-80)
        y = -3227 + ax[1]*(-80)
        pawn.set_actor_location(unreal.Vector(x, y, 555), False, True)
        dx, dy = 32172 - x, -4166 - y
        fy = math.degrees(math.atan2(dy, dx))
        pawn.set_actor_rotation(unreal.Rotator(0, 0, fy), False)
        pc.set_control_rotation(unreal.Rotator(0, -16, fy))
        state["step"] = 3
        state["n"] = 0
        return
    if state["step"] == 3:
        unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, SHOT_DIR + "/ge143_02.png")
        state["step"] = 4
        state["n"] = 0
        return
    if state["step"] == 4:
        # bank close view, similar to shot 08
        src = (29600.0, -3200.0, 520.0)
        dst = (30500.0, -3900.0, 280.0)
        pawn.set_actor_location(unreal.Vector(*src), False, True)
        dx, dy, dz = dst[0]-src[0], dst[1]-src[1], dst[2]-src[2]
        fy = math.degrees(math.atan2(dy, dx))
        pawn.set_actor_rotation(unreal.Rotator(0, 0, fy), False)
        pc.set_control_rotation(unreal.Rotator(0, -22, fy))
        state["step"] = 5
        state["n"] = 0
        return
    if state["step"] == 5:
        unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, SHOT_DIR + "/ge143_03.png")
        state["step"] = 6
        state["n"] = 0
        return
    if state["step"] == 6:
        # lake regression
        src = (19030.0, 17000.0, 430.0)
        dst = (18200.0, 16600.0, 300.0)
        pawn.set_actor_location(unreal.Vector(*src), False, True)
        dx, dy = dst[0]-src[0], dst[1]-src[1]
        fy = math.degrees(math.atan2(dy, dx))
        pawn.set_actor_rotation(unreal.Rotator(0, 0, fy), False)
        pc.set_control_rotation(unreal.Rotator(0, -28, fy - 18))
        state["step"] = 7
        state["n"] = 0
        return
    if state["step"] == 7:
        unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, SHOT_DIR + "/ge143_lake.png")
        state["step"] = 8
        state["n"] = 0
        return
    if state["step"] == 8:
        if state["handle"] is not None:
            unreal.unregister_slate_post_tick_callback(state["handle"])
            state["handle"] = None
        with open(SHOT_DIR + "/ge143_shots_done.txt", "w") as f:
            f.write("done")
        print("SHOTS_DONE")

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
print("shot sequence started")
