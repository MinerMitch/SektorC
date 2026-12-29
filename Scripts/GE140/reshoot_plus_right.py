
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
cmc = pawn.character_movement

for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    if a.get_actor_label() == "SektorC_DayNightManager" or "DayNight" in a.get_class().get_name():
        try:
            a.set_time_of_day(13.5)
        except Exception:
            pass
unreal.SystemLibrary.execute_console_command(w, "ShowFlag.Splines 0", pc)

ps = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart)[0]
ps_loc = ps.get_actor_location()
ps_yaw = ps.get_actor_rotation().yaw
fwd = unreal.MathLibrary.get_forward_vector(unreal.Rotator(0.0, ps_yaw, 0.0))
right = unreal.MathLibrary.get_right_vector(unreal.Rotator(0.0, ps_yaw, 0.0))

# +right * 420 places m_002 squarely in the center of the open Salzstrasse asphalt road!
road_loc = unreal.Vector(ps_loc.x + right.x * 420.0, ps_loc.y + right.y * 420.0, ps_loc.z + 5.0)

state = {"phase": "s07_prep", "t": 0.0, "jumped": False, "s09": False, "h": None}

def done():
    if state["h"]:
        unreal.unregister_slate_post_tick_callback(state["h"])
        state["h"] = None

def tick(dt):
    state["t"] += dt
    ph = state["phase"]

    if ph == "s07_prep":
        pawn.set_actor_location(road_loc, False, False)
        pawn.set_actor_rotation(unreal.Rotator(0.0, ps_yaw, 0.0), False)
        pc.set_control_rotation(unreal.Rotator(pitch=-10.0, yaw=ps_yaw + 145.0, roll=0.0))
        if sa:
            sa.set_editor_property("target_arm_length", 215.0)
        state["phase"] = "s07_take"
        state["t"] = 0.0

    elif ph == "s07_take":
        if state["t"] >= 0.7:
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/07_haare_seite_vorne.png")
            state["phase"] = "s08_prep"
            state["t"] = 0.0

    elif ph == "s08_prep":
        if state["t"] >= 1.6:
            pawn.set_actor_location(road_loc, False, False)
            pawn.set_actor_rotation(unreal.Rotator(0.0, ps_yaw, 0.0), False)
            pc.set_control_rotation(unreal.Rotator(pitch=-10.0, yaw=ps_yaw - 42.0, roll=0.0))
            if sa:
                sa.set_editor_property("target_arm_length", 290.0)
            cmc.set_editor_property("max_walk_speed", 850.0)
            state["phase"] = "s08_run"
            state["t"] = 0.0

    elif ph == "s08_run":
        pawn.add_movement_input(fwd, 1.0)
        spd = pawn.get_velocity().length()
        if not state.get("s08") and state["t"] >= 0.90 and spd > 600.0:
            state["s08"] = True
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/08_bewegung_walk_sprint.png")
        if state["t"] >= 2.3:
            state["phase"] = "s09_prep"
            state["t"] = 0.0

    elif ph == "s09_prep":
        if state["t"] >= 0.5:
            pawn.set_actor_location(road_loc, False, False)
            pawn.set_actor_rotation(unreal.Rotator(0.0, ps_yaw, 0.0), False)
            pc.set_control_rotation(unreal.Rotator(pitch=-8.0, yaw=ps_yaw - 48.0, roll=0.0))
            if sa:
                sa.set_editor_property("target_arm_length", 300.0)
            cmc.set_editor_property("max_walk_speed", 500.0)
            state["phase"] = "s09_jump"
            state["t"] = 0.0

    elif ph == "s09_jump":
        pawn.add_movement_input(fwd, 1.0)
        if not state["jumped"] and state["t"] >= 0.35:
            state["jumped"] = True
            pawn.jump()
        if state["jumped"] and not state["s09"] and cmc.is_falling() and state["t"] >= 0.62:
            state["s09"] = True
            unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/09_bewegung_jump.png")
        if state["t"] >= 2.5:
            done()

state["h"] = unreal.register_slate_post_tick_callback(tick)
print("Plus-right road reshoot triggered!")
