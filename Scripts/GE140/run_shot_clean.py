
import unreal

w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
sa = pawn.get_component_by_class(unreal.SpringArmComponent)
cmc = pawn.character_movement

# Reset to PlayerStart on the asphalt
ps = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerStart)[0]
ps_loc = ps.get_actor_location()
ps_yaw = ps.get_actor_rotation().yaw
run_dir = unreal.MathLibrary.get_forward_vector(unreal.Rotator(0.0, ps_yaw + 180.0, 0.0))

pawn.set_actor_location(unreal.Vector(ps_loc.x, ps_loc.y, ps_loc.z + 5.0), False, False)
pawn.set_actor_rotation(unreal.Rotator(0.0, ps_yaw + 180.0, 0.0), False)
cmc.set_editor_property("max_walk_speed", 750.0)

# Side-3/4 camera on the open asphalt
pc.set_control_rotation(unreal.Rotator(pitch=-10.0, yaw=ps_yaw + 180.0 - 45.0, roll=0.0))
if sa:
    sa.set_editor_property("target_arm_length", 270.0)

st = {"t": 0.0, "shot": False, "h": None}
def tick_run(dt):
    st["t"] += dt
    pawn.add_movement_input(run_dir, 1.0)
    spd = pawn.get_velocity().length()
    if not st["shot"] and st["t"] >= 0.75 and spd > 400.0:
        st["shot"] = True
        unreal.AutomationLibrary.take_high_res_screenshot(1920, 1080, "D:/SektorC/Scripts/GE140/shots/03_m002_laufen.png")
    if st["t"] >= 1.8:
        unreal.unregister_slate_post_tick_callback(st["h"])

st["h"] = unreal.register_slate_post_tick_callback(tick_run)
print("Clean asphalt run shot triggered!")
