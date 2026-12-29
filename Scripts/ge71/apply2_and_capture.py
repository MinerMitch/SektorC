import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

ppv = dn = sun = sky = fog = atmo = None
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
    elif cls == "SceneCapture2D":
        a.destroy_actor()

if ppv:
    s = ppv.settings
    s.override_auto_exposure_method = True
    s.auto_exposure_method = unreal.AutoExposureMethod.AEM_HISTOGRAM
    s.override_auto_exposure_bias = True
    s.auto_exposure_bias = 1.75
    s.override_auto_exposure_min_brightness = True
    s.auto_exposure_min_brightness = -0.8
    s.override_auto_exposure_max_brightness = True
    s.auto_exposure_max_brightness = 3.4
    s.override_ambient_occlusion_intensity = True
    s.ambient_occlusion_intensity = 0.22
    s.override_film_toe = True
    s.film_toe = 0.34
    s.override_film_slope = True
    s.film_slope = 0.86
    s.override_color_contrast = True
    s.color_contrast = unreal.Vector4(1.00, 1.00, 1.00, 1.0)
    s.override_color_gamma = True
    s.color_gamma = unreal.Vector4(1.05, 1.05, 1.05, 1.0)
    s.override_vignette_intensity = True
    s.vignette_intensity = 0.03
    s.override_white_temp = True
    s.white_temp = 6500.0
    ppv.settings = s
    ppv.modify()

if atmo:
    ac = atmo.get_component_by_class(unreal.SkyAtmosphereComponent)
    if ac:
        ac.set_multi_scattering_factor(1.35)
        ac.set_sky_luminance_factor(unreal.LinearColor(1.55, 1.60, 1.70, 1.0))
        atmo.modify()

if sky:
    sc = sky.light_component
    sc.set_editor_property("min_occlusion", 0.55)
    sc.set_editor_property("occlusion_tint", unreal.Color(115, 130, 155, 255))
    sky.modify()

if dn:
    dn.set_editor_property("sun_max_intensity_lux", 13.5)
    dn.set_editor_property("sky_light_day_intensity", 6.5)
    dn.set_editor_property("time_of_day_hours", 12.5)
    dn.modify()
    dn.call_method("ApplyLightingForCurrentTime")

if sky:
    sky.light_component.recapture_sky()
    sky.modify()
if sun:
    sun.modify()
if fog:
    fog.modify()

print(f"SUN={sun.light_component.intensity:.2f} SKY={sky.light_component.intensity:.2f} MIN_OCC={sky.light_component.get_editor_property('min_occlusion'):.2f}")

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("DIRTY_AFTER_SAVE:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))

# Capture 2 clean midday screenshots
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
    s = ppv.settings
    s.override_dynamic_global_illumination_method = True
    s.dynamic_global_illumination_method = unreal.DynamicGlobalIlluminationMethod.NONE
    s.override_reflection_method = True
    s.reflection_method = unreal.ReflectionMethod.NONE
    cap_comp.post_process_settings = s
    cap_comp.post_process_blend_weight = 1.0

def snap(cam_loc, target_loc, filename):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target_loc)
    cap_actor.set_actor_location_and_rotation(cam_loc, rot, False, True)
    for _ in range(5):
        cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, filename)
    print("CAPTURED:", os.path.join(out_dir, filename))

cam1 = unreal.Vector(-3500.0, -14500.0, 1980.0)
tgt1 = unreal.Vector(-6200.0, -16800.0, 1950.0)
snap(cam1, tgt1, "01_mittag_hell_salzstrasse.png")

cam2 = unreal.Vector(-2800.0, -13400.0, 2950.0)
tgt2 = unreal.Vector(-6400.0, -17000.0, 1700.0)
snap(cam2, tgt2, "02_mittag_hell_uebersicht.png")

cap_actor.destroy_actor()

dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
if len(dirty_c) > 0 or len(dirty_m) > 0:
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print("FINAL_DIRTY:", len(dirty_c), "FINAL_DIRTY_MAPS:", len(dirty_m))
