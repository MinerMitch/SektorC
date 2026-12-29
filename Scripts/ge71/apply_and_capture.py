import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

ppv = dn = sun = sky = fog = atmo = None
player_starts = []

for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if cls == "PostProcessVolume" and ("Noir" in lbl or a.unbound):
        ppv = a
    elif "DayNight" in cls:
        dn = a
    elif cls == "DirectionalLight":
        sun = a
    elif cls == "SkyLight":
        sky = a
    elif cls == "ExponentialHeightFog":
        fog = a
    elif cls == "SkyAtmosphere":
        atmo = a
    elif cls == "PlayerStart":
        player_starts.append((lbl, a.get_actor_location(), a.get_actor_rotation()))
    elif cls == "SceneCapture2D":
        a.destroy_actor()

# 1) Apply DayNightManager C++ midday curve (12:30 noon)
if dn:
    dn.set_editor_property("sun_max_intensity_lux", 14.5)
    dn.set_editor_property("sky_light_day_intensity", 2.85)
    dn.set_editor_property("time_of_day_hours", 12.5)
    dn.modify()
    dn.call_method("ApplyLightingForCurrentTime")
    print(f"DN_OK: elev={dn.get_editor_property('current_sun_elevation_deg'):.2f} az={dn.get_editor_property('current_sun_azimuth_deg'):.2f} night={dn.get_editor_property('current_night_factor'):.2f}")

if sun:
    sun.modify()
    c = sun.light_component
    print(f"SUN_NOW: rot={sun.get_actor_rotation()} int={c.intensity:.2f} temp={c.temperature:.0f} ind={c.indirect_lighting_intensity:.2f}")
if sky:
    sky.modify()
    c = sky.light_component
    print(f"SKY_NOW: int={c.intensity:.2f} ind={c.indirect_lighting_intensity:.2f} lower={c.lower_hemisphere_color}")
if fog:
    fog.modify()
    c = fog.component
    print(f"FOG_NOW: dens={c.fog_density:.4f} max_op={c.fog_max_opacity:.2f} start={c.start_distance:.0f} color={c.fog_inscattering_luminance}")

# 2) Save level cleanly
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("DIRTY_AFTER_SAVE:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))

# 3) Capture 2 midday screenshots
out_dir = r"D:\SektorC\Screenshots\ge71"
os.makedirs(out_dir, exist_ok=True)

rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap_actor = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
cap_comp = cap_actor.capture_component2d
cap_comp.texture_target = rt
cap_comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cap_comp.capture_every_frame = False
cap_comp.capture_on_movement = False
cap_comp.fov_angle = 65.0
if ppv:
    cap_comp.post_process_settings = ppv.settings
    cap_comp.post_process_blend_weight = 1.0

def snap(cam_loc, target_loc, filename):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target_loc)
    cap_actor.set_actor_location_and_rotation(cam_loc, rot, False, True)
    for _ in range(5):
        cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, filename)
    print("CAPTURED:", os.path.join(out_dir, filename))

# Shot 1: Salzstrasse 37 street perspective
ps_loc = player_starts[0][1]
ps_rot = player_starts[0][2]
fwd = unreal.MathLibrary.get_forward_vector(ps_rot)
cam1 = unreal.Vector(ps_loc.x, ps_loc.y, ps_loc.z + 180.0)
tgt1 = unreal.Vector(ps_loc.x + fwd.x * 2500.0, ps_loc.y + fwd.y * 2500.0, ps_loc.z + 320.0)
snap(cam1, tgt1, "01_mittag_hell_salzstrasse.png")

# Shot 2: Elevated overview over Schlossberg streets, houses, snow & winter sky
cam2 = unreal.Vector(-3200.0, -13800.0, 2850.0)
tgt2 = unreal.Vector(-6200.0, -16800.0, 1750.0)
snap(cam2, tgt2, "02_mittag_hell_uebersicht.png")

cap_actor.destroy_actor()

dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
if len(dirty_c) > 0 or len(dirty_m) > 0:
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print("FINAL_DIRTY:", len(dirty_c), "FINAL_DIRTY_MAPS:", len(dirty_m))
