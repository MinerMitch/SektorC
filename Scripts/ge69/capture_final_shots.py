
import unreal, os

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()

# Save M_Fahrbahn_Winter_Mafia2 and verify 0 dirty first
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)

out_dir = r"D:\SektorC\Screenshots\ge69"
os.makedirs(out_dir, exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)

cap_actor = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0), transient=True)
cap_comp = cap_actor.capture_component2d
cap_comp.set_editor_property("texture_target", rt)
cap_comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
cap_comp.set_editor_property("capture_every_frame", False)
cap_comp.set_editor_property("capture_on_movement", False)
cap_comp.set_editor_property("fov_angle", 58.0)

def shoot(fname, cam, tgt):
    rot = unreal.MathLibrary.find_look_at_rotation(cam, tgt)
    cap_actor.set_actor_location_and_rotation(cam, rot, False, True)
    cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)
    print("CAPTURED:", os.path.join(out_dir, fname))

# Snowbank A at (-37632.4, 5816.5, 2176.9), n=(-0.9554, 0.2954) (points into road), t=(0.2954, 0.9554) (along street)
# Snowbank B at (-37501.9, 6238.6, 2165.5) and (-37969.3, 4753.9, 2224.8) — straight sunlit street corridor!
sb_pt = unreal.Vector(-37632.4, 5816.5, 2176.9)
n_rd  = unreal.Vector(-0.9554, 0.2954, 0.0)   # into road
t_st  = unreal.Vector(0.2954, 0.9554, 0.0)    # along street

# Shot 1 (Day): Street-level Mafia-2 view: 3D snowbanks along granite curb, wet tire-track road + curb slush, sunlit grounded damp building plinths!
shoot(
    "01_strasse_schneewaelle_matsch.png",
    sb_pt + n_rd * 320.0 - t_st * 620.0 + unreal.Vector(0, 0, 175.0),
    sb_pt + n_rd * 120.0 + t_st * 580.0 + unreal.Vector(0, 0, 95.0)
)

# Shot 3 (Day Overview): Elevated street corridor showing buildings, damp plinths, 3D snowbanks, wet-track road & snowy roofs
shoot(
    "03_uebersicht_realismus.png",
    sb_pt + n_rd * 520.0 - t_st * 1350.0 + unreal.Vector(0, 0, 620.0),
    sb_pt + n_rd * 80.0 + t_st * 950.0 + unreal.Vector(0, 0, 260.0)
)

# Shot 2 (Blue-Hour Dusk/Night): Warm glowing parallax windows + snowy street & snowbanks clearly visible!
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
    if mpc_dn:
        unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc_dn, "NightFactor", 0.90)
    if dir_light:
        dir_light.set_actor_rotation(unreal.Rotator(pitch=-18.0, yaw=orig_sun_rot.yaw, roll=0.0), False)
        dir_light.light_component.set_intensity(1.05)
        dir_light.light_component.set_light_color(unreal.LinearColor(0.38, 0.52, 0.88, 1.0))
    if sky_light:
        sky_light.light_component.set_intensity(0.68)

    curb_pt = unreal.Vector(-38733.3, 7223.6, 2179.0)
    fwd     = unreal.Vector(0.476, 0.879, 0.0)
    right   = unreal.Vector(0.879, -0.476, 0.0)
    shoot(
        "02_fenster_daemmerung_nacht.png",
        curb_pt + fwd * 850.0 - right * 950.0 + unreal.Vector(0, 0, 360.0),
        curb_pt - fwd * 450.0 + right * 250.0 + unreal.Vector(0, 0, 420.0)
    )
finally:
    if mpc_dn:
        unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc_dn, "NightFactor", orig_nf)
    if dir_light:
        dir_light.set_actor_rotation(orig_sun_rot, False)
        dir_light.light_component.set_intensity(orig_sun_int)
        dir_light.light_component.set_light_color(unreal.LinearColor(orig_sun_col.r/255.0, orig_sun_col.g/255.0, orig_sun_col.b/255.0, 1.0))
    if sky_light:
        sky_light.light_component.set_intensity(orig_sky_int)

eas.destroy_actor(cap_actor)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"FINAL_DIRTY_CHECK: content={len(dirty_c)}, maps={len(dirty_m)}")

