
import unreal, os

EAL = unreal.EditorAssetLibrary
MEL = unreal.MaterialEditingLibrary
UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
RL = unreal.RenderingLibrary

# 1. Check M_Foliage_Leaf_Realistic opacity mask
m_leaf = EAL.load_asset("/Game/SektorC/Materials/Foliage/M_Foliage_Leaf_Realistic")
om_node = MEL.get_material_property_input_node(m_leaf, unreal.MaterialProperty.MP_OPACITY_MASK)
om_out = MEL.get_material_property_input_node_output_name(m_leaf, unreal.MaterialProperty.MP_OPACITY_MASK)
print("LEAF_OPACITY_MASK:", om_node.get_name() if om_node else None, "out:", om_out, "clip:", m_leaf.get_editor_property("opacity_mask_clip_value"))

# 2. Check current sun & skylight & find a clean park + street spot with Fichte + Birke + Laub_Gross
sun = None
sky = None
snow_vfx = []
for a in EAS.get_all_level_actors():
    lbl = a.get_actor_label()
    if lbl == "SC_Sonne" or isinstance(a, unreal.DirectionalLight):
        sun = a
    elif lbl == "SC_SkyLight" or isinstance(a, unreal.SkyLight):
        sky = a
    elif "Snow" in lbl or "Schnee" in lbl:
        snow_vfx.append(a)

orig_sun = None
if sun:
    lc = sun.light_component
    orig_sun = (sun.get_actor_rotation(), lc.intensity, lc.temperature)
    print("ORIG_SUN:", sun.get_actor_label(), orig_sun)
    # Temporarily set crisp bright winter daylight for clear inspection screenshots
    sun.set_actor_rotation(unreal.Rotator(-38.0, -135.0, 0.0), False)
    lc.set_intensity(6.5)
    lc.set_temperature(6800.0)

orig_sky = None
if sky:
    sc = sky.light_component
    orig_sky = sc.intensity
    sc.set_intensity(2.2)
    sc.recapture_sky()

# Temporarily hide Niagara snowfall actors only for crisp tree visibility in screenshot
hidden_vfx = []
for v in snow_vfx:
    if not v.is_hidden_ed():
        v.set_is_temporarily_hidden_in_editor(True)
        hidden_vfx.append(v)

world = UES.get_editor_world()
os.makedirs(r"D:\SektorC\Screenshots", exist_ok=True)

def capture_day(cam_loc, tgt_loc, out_name, fov=62.0):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, tgt_loc)
    rt = RL.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc, rot)
    comp = cap.capture_component2d
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    comp.set_editor_property("capture_every_frame", False)
    comp.set_editor_property("capture_on_movement", False)
    comp.set_editor_property("fov_angle", fov)
    # Bright clean post-process on capture so shadows aren't crushed
    pps = comp.get_editor_property("post_process_settings")
    pps.set_editor_property("override_auto_exposure_bias", True)
    pps.set_editor_property("auto_exposure_bias", 1.2)
    comp.set_editor_property("post_process_settings", pps)
    comp.capture_scene()
    RL.export_render_target(world, rt, r"D:\SektorC\Screenshots", out_name)
    cap.destroy_actor()
    print("SAVED_SHOT:", out_name)

# Shot 1: Elevated clear close-up looking at Fichte + Birke/Laub_Gross in the snowy park
capture_day(
    unreal.Vector(-18300.0, 33800.0, 1450.0),
    unreal.Vector(-19830.0, 32224.0, 1150.0),
    "ge62_uhd_winter_closeup.png",
    fov=58.0
)

# Shot 2: Elevated park & street overview showing dozens of UltraHD winter trees + buildings in Chemnitz snow
capture_day(
    unreal.Vector(-17200.0, 35200.0, 2900.0),
    unreal.Vector(-20000.0, 31500.0, 900.0),
    "ge62_uhd_winter_overview.png",
    fov=66.0
)

# Restore sun, sky, snowfall VFX
if sun and orig_sun:
    sun.set_actor_rotation(orig_sun[0], False)
    sun.light_component.set_intensity(orig_sun[1])
    sun.light_component.set_temperature(orig_sun[2])
if sky and orig_sky is not None:
    sky.light_component.set_intensity(orig_sky)
    sky.light_component.recapture_sky()
for v in hidden_vfx:
    v.set_is_temporarily_hidden_in_editor(False)

# Save level so 0 dirty packages remain
unreal.EditorLevelLibrary.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty = len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
print("FINAL_DIRTY:", dirty)

