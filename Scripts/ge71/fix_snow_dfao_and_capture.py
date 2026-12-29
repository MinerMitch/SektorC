import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

ppv = None
sky = None
fixed_snow = 0

for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if cls == "PostProcessVolume" and ("Noir" in lbl or a.unbound):
        ppv = a
    elif cls == "SkyLight":
        sky = a
    elif cls == "SceneCapture2D":
        a.destroy_actor()
    elif "schneefall" in lbl.lower():
        for mc in a.get_components_by_class(unreal.PrimitiveComponent):
            mc.set_editor_property("cast_shadow", False)
            mc.set_editor_property("affect_distance_field_lighting", False)
            mc.set_editor_property("affect_dynamic_indirect_lighting", False)
            mc.set_editor_property("b_affect_indirect_lighting_while_hidden", False) if hasattr(mc, "b_affect_indirect_lighting_while_hidden") else None
        a.modify()
        fixed_snow += 1
        print("FIXED_SNOW_ACTOR:", lbl)

if sky:
    c = sky.light_component
    c.set_editor_property("min_occlusion", 0.25)
    c.recapture_sky()
    sky.modify()
    print("SKYLIGHT_UPDATED: min_occlusion=0.25, recaptured")

print("TOTAL_FIXED_SNOW:", fixed_snow)

# Save level cleanly
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("DIRTY_AFTER_SAVE:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))

# Capture 2 midday screenshots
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

# Shot 1: Street-level view along intersection / Salzstrasse with houses, snow, shadows & sky
cam1 = unreal.Vector(-3500.0, -14500.0, 1980.0)
tgt1 = unreal.Vector(-6200.0, -16800.0, 1950.0)
snap(cam1, tgt1, "01_mittag_hell_salzstrasse.png")

# Shot 2: Elevated overview over Schlossberg streets, houses, park, snow & winter sky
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
