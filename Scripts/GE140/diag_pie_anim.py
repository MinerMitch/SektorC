
import unreal, os

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if not les.is_in_play_in_editor():
    les.editor_request_begin_play()

state = {"phase": 0, "t": 0.0, "handle": None, "done": False}
LOG = r"C:\Users\heini\ge140_diag_pie.txt"
if os.path.exists(LOG): os.remove(LOG)

def log(m):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(m + "\n")

def tick(dt):
    try:
        state["t"] += dt
        w = unreal.EditorLevelLibrary.get_game_world()
        if not w:
            if state["t"] > 12:
                log("TIMEOUT no game world")
                state["done"] = True
                if state["handle"]: unreal.unregister_slate_post_tick_callback(state["handle"])
            return
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        pawn = pc.get_controlled_pawn() if pc else None
        if not pawn:
            return
        if state["phase"] == 0:
            state["phase"] = 1
            state["t"] = 0.0
            log(f"PAWN={pawn.get_name()} class={pawn.get_class().get_name()}")
            for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
                ai = c.get_anim_instance()
                leader = c.get_editor_property("leader_pose_component")
                skm = c.get_editor_property("skeletal_mesh_asset")
                log(f"  SKM {c.get_name()}: mesh={skm.get_name() if skm else None} ai={ai.get_name() if ai else None} ({ai.get_class().get_name() if ai else None}) leader={leader.get_name() if leader else None} pause={c.get_editor_property('pause_anims')} mode={c.get_editor_property('animation_mode')}")
                if ai:
                    for prop in ["ground_speed", "should_move", "is_falling", "velocity", "direction"]:
                        try:
                            v = ai.get_editor_property(prop)
                            log(f"    init {prop}={v}")
                        except Exception:
                            pass
            return

        pawn.add_movement_input(unreal.Vector(1, 0, 0), 1.0, True)
        if state["phase"] == 1 and state["t"] >= 0.4:
            state["phase"] = 2
        if state["phase"] >= 2 and state["phase"] <= 6:
            if state["t"] >= 0.4 + (state["phase"] - 2) * 0.2:
                spd = pawn.get_velocity().length()
                log(f"SAMPLE p={state['phase']} t={state['t']:.2f} spd={spd:.1f}")
                for c in pawn.get_components_by_class(unreal.SkeletalMeshComponent):
                    if c.get_name() in ("CharacterMesh0", "M002_Body", "M002_Bottom"):
                        ai = c.get_anim_instance()
                        fl = c.get_socket_location("foot_l")
                        fr = c.get_socket_location("foot_r")
                        tl = c.get_socket_rotation("thigh_l")
                        tr = c.get_socket_rotation("thigh_r")
                        has_fl = c.does_socket_exist("foot_l")
                        has_tl = c.does_socket_exist("thigh_l")
                        ai_info = ""
                        if ai:
                            parts = []
                            for prop in ["ground_speed", "should_move", "is_falling", "velocity"]:
                                try:
                                    parts.append(f"{prop}={ai.get_editor_property(prop)}")
                                except Exception:
                                    pass
                            ai_info = " ".join(parts)
                        log(f"  {c.get_name()}: has_fl={has_fl} has_tl={has_tl} fl=({fl.x:.1f},{fl.y:.1f},{fl.z:.1f}) fr=({fr.x:.1f},{fr.y:.1f},{fr.z:.1f}) tl_p={tl.pitch:.1f} tr_p={tr.pitch:.1f} | {ai_info}")
                state["phase"] += 1
        if state["phase"] > 6 or state["t"] > 5.0:
            log("DONE")
            state["done"] = True
            if state["handle"]:
                unreal.unregister_slate_post_tick_callback(state["handle"])
            les.editor_request_end_play()
    except Exception as e:
        log("ERR: " + str(e))
        state["done"] = True
        if state["handle"]:
            unreal.unregister_slate_post_tick_callback(state["handle"])
        les.editor_request_end_play()

state["handle"] = unreal.register_slate_post_tick_callback(tick)
print("DIAG_PIE_STARTED")
