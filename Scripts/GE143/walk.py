import unreal, math, json, os

OUT = "C:/Users/heini/ge143_walk.json"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
gw = ues.get_game_world()
print("PIE", les.is_in_play_in_editor(), "gw", gw)

yaw = math.radians(75.37)
ax = (math.cos(yaw), math.sin(yaw))

pc = unreal.GameplayStatics.get_player_controller(gw, 0)
pawn = unreal.GameplayStatics.get_player_pawn(gw, 0)
print("pawn", pawn.get_class().get_name(), pawn.get_actor_label())

# start on negative gravel path
along0 = -780.0
sx = 27858 + ax[0]*along0
sy = -3227 + ax[1]*along0
pawn.set_actor_location(unreal.Vector(sx, sy, 463 + 95), False, True)
face_yaw = 75.37
pawn.set_actor_rotation(unreal.Rotator(0, 0, face_yaw), False)
pc.set_control_rotation(unreal.Rotator(0, -8, face_yaw))
unreal.SystemLibrary.execute_console_command(gw, "ShowFlag.Splines 0", pc)
for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor):
    if "DayNight" in a.get_class().get_name():
        a.set_time_of_day(13.5)
        print("TIME", a.get_formatted_time_string())

state = {"n": 0, "handle": None, "log": [], "phase": "fwd", "shots": 0}

def along_of(p):
    dx, dy = p.x - 27858, p.y + 3227
    return dx*ax[0] + dy*ax[1]

def finish():
    if state["handle"] is not None:
        unreal.unregister_slate_post_tick_callback(state["handle"])
        state["handle"] = None
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(state["log"], f)
    print("WALK_DONE", len(state["log"]))

def on_tick(dt):
    try:
        state["n"] += 1
        p = pawn.get_actor_location()
        al = along_of(p)
        if state["n"] % 10 == 0:
            state["log"].append({"n": state["n"], "phase": state["phase"], "along": round(al,1), "z": round(p.z,1), "x": round(p.x,1), "y": round(p.y,1)})
        if state["phase"] == "fwd":
            pawn.add_movement_input(unreal.Vector(ax[0], ax[1], 0), 1.0, False)
            if al > 560 or state["n"] > 900:
                state["phase"] = "back"
                state["log"].append({"event": "turn", "along": round(al,1), "z": round(p.z,1)})
                pawn.set_actor_rotation(unreal.Rotator(0, 0, face_yaw + 180), False)
        elif state["phase"] == "back":
            pawn.add_movement_input(unreal.Vector(-ax[0], -ax[1], 0), 1.0, False)
            if al < -760 or state["n"] > 1800:
                state["log"].append({"event": "done", "along": round(al,1), "z": round(p.z,1)})
                finish()
    except Exception:
        import traceback
        state["log"].append({"err": traceback.format_exc()})
        finish()

state["handle"] = unreal.register_slate_post_tick_callback(on_tick)
print("walk started")
