
import unreal, os

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

out_dir = r"D:\SektorC\Screenshots\ge69"
os.makedirs(out_dir, exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)

# Find DirectionalLight & SkyLight to temporarily dim for dusk/night shot
dir_light = None
sky_light = None
for a in eas.get_all_level_actors():
    cls = a.get_class().get_name()
    if cls == "DirectionalLight" and dir_light is None:
        dir_light = a
    elif cls == "SkyLight" and sky_light is None:
        sky_light = a

mpc_dn = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
orig_nf = unreal.MaterialLibrary.get_scalar_parameter_value(world, mpc_dn, "NightFactor") if mpc_dn else 0.0
orig_sun_rot = dir_light.get_actor_rotation() if dir_light else None
orig_sun_int = dir_light.light_component.intensity if dir_light else None
orig_sun_col = dir_light.light_component.light_color if dir_light else None
orig_sky_int = sky_light.light_component.intensity if sky_light else None

try:
    # Set atmospheric winter dusk/night lighting
    if mpc_dn:
        unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc_dn, "NightFactor", 0.92)
    if dir_light:
        dir_light.set_actor_rotation(unreal.Rotator(pitch=-14.0, yaw=orig_sun_rot.yaw, roll=0.0), False)
        dir_light.light_component.set_intensity(0.35)
        dir_light.light_component.set_light_color(unreal.LinearColor(0.32, 0.45, 0.78, 1.0))
    if sky_light:
        sky_light.light_component.set_intensity(0.22)

    cap_actor = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0), transient=True)
    cap_comp = cap_actor.capture_component2d
    cap_comp.set_editor_property("texture_target", rt)
    cap_comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    cap_comp.set_editor_property("capture_every_frame", False)
    cap_comp.set_editor_property("capture_on_movement", False)
    cap_comp.set_editor_property("fov_angle", 58.0)

    curb_pt = unreal.Vector(-38733.3, 7223.6, 2179.0)
    fwd     = unreal.Vector(0.476, 0.879, 0.0)
    right   = unreal.Vector(0.879, -0.476, 0.0)

    cam = curb_pt + fwd * 820.0 - right * 950.0 + unreal.Vector(0, 0, 340.0)
    tgt = curb_pt - fwd * 450.0 + right * 250.0 + unreal.Vector(0, 0, 440.0)
    rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
    cap_actor.set_actor_location_and_rotation(cam, rot, False, True)
    cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, "02_fenster_daemmerung_nacht.png")
    print("CAPTURED:", os.path.join(out_dir, "02_fenster_daemmerung_nacht.png"))
    eas.destroy_actor(cap_actor)
finally:
    # Restore original lighting cleanly
    if mpc_dn:
        unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc_dn, "NightFactor", orig_nf)
    if dir_light:
        dir_light.set_actor_rotation(orig_sun_rot, False)
        dir_light.light_component.set_intensity(orig_sun_int)
        dir_light.light_component.set_light_color(unreal.LinearColor(orig_sun_col.r/255.0, orig_sun_col.g/255.0, orig_sun_col.b/255.0, 1.0))
    if sky_light:
        sky_light.light_component.set_intensity(orig_sky_int)

# Save to clear any transient dirty flag and verify 0 dirty
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY_CHECK: content={len(dirty_c)}, maps={len(dirty_m)}")

