
import os
import unreal

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

ppv = None
dn = None
snow_actor = None
for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if cls == "PostProcessVolume" and ("Noir" in lbl or a.unbound):
        ppv = a
    elif cls == "SceneCapture2D":
        a.destroy_actor()
    elif "DayNight" in lbl:
        dn = a
    elif lbl == "SC_Niagara_Schneefall_Realistisch":
        snow_actor = a

out_dir = r"D:\SektorC\Screenshots\ge72"
os.makedirs(out_dir, exist_ok=True)

cam1 = unreal.Vector(-3500.0, -14500.0, 1980.0)
tgt1 = unreal.Vector(-6200.0, -16800.0, 1950.0)
if snow_actor:
    snow_actor.set_actor_location(unreal.Vector(-4300.0, -15200.0, 1680.0), False, True)
    nc = snow_actor.niagara_component
    nc.reinitialize_system()
    nc.activate(True)
    nc.advance_simulation_by_time(3.0, 0.05)
    print("Advanced Niagara simulation by 3.0s!")

rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap_actor = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
cap_comp = cap_actor.capture_component2d
cap_comp.texture_target = rt
cap_comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cap_comp.capture_every_frame = False
cap_comp.capture_on_movement = False
cap_comp.fov_angle = 65.0

if ppv:
    s = ppv.settings
    s.override_dynamic_global_illumination_method = True
    s.dynamic_global_illumination_method = unreal.DynamicGlobalIlluminationMethod.NONE
    s.override_reflection_method = True
    s.reflection_method = unreal.ReflectionMethod.NONE
    cap_comp.post_process_settings = s
    cap_comp.post_process_blend_weight = 1.0

def set_dn_time(h):
    if not dn:
        return
    dn.set_editor_property("time_of_day_hours", float(h))
    try:
        dn.call_method("ApplyLightingForCurrentTime")
    except Exception:
        try:
            dn.call_method("SetTimeOfDay", (float(h),))
        except Exception as e2:
            print("DN call_method note:", e2)

def snap(cam_loc, target_loc, filename):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target_loc)
    cap_actor.set_actor_location_and_rotation(cam_loc, rot, False, True)
    for _ in range(6):
        cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, filename)
    print("CAPTURED:", os.path.join(out_dir, filename))

orig_time = dn.get_editor_property("time_of_day_hours") if dn else 12.5

# Shot 1: Midday (12.5h)
set_dn_time(12.5)
print("Day lighting: time=12.5, nf=", dn.get_editor_property("current_night_factor") if dn else 0)
snap(cam1, tgt1, "01_niagara_schnee_tag.png")

# Shot 2: Dusk / Evening (find blue hour ~0.75-0.95 NightFactor)
if dn:
    for h_try in [16.3, 16.6, 17.0, 17.5, 18.2]:
        set_dn_time(h_try)
        nf = dn.get_editor_property("current_night_factor")
        print(f"  probe hour={h_try}: night_factor={nf:.3f}")
        if nf >= 0.75:
            break
snap(cam1, tgt1, "02_niagara_schnee_daemmerung.png")

# Restore midday
set_dn_time(orig_time)
cap_actor.destroy_actor()
print("CAPTURE_COMPLETE")

