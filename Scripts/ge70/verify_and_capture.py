import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mpc = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/Materials/Ampeln_Live/MPC_TrafficLights")
dn_mpc = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/Materials/MPC_DayNight")

# Clean up any leftover SceneCapture2D
for a in actor_sub.get_all_level_actors():
    if a.get_class().get_name() == "SceneCapture2D":
        a.destroy_actor()

# Find Sun DirectionalLight so we can do clean dusk lighting for Shot 2 and restore afterwards
sun_light = None
for a in actor_sub.get_all_level_actors():
    if a.get_class().get_name() == "DirectionalLight":
        sun_light = a
        break

orig_sun_rot = sun_light.get_actor_rotation() if sun_light else None
orig_sun_int = sun_light.light_component.intensity if sun_light else None

def set_mpc_phase(a_r, a_y, a_g, b_r, b_y, b_g, pa_r, pa_g, pb_r, pb_g, boost):
    ml = unreal.MaterialLibrary
    ml.set_scalar_parameter_value(world, mpc, "A_Red", a_r)
    ml.set_scalar_parameter_value(world, mpc, "A_Yellow", a_y)
    ml.set_scalar_parameter_value(world, mpc, "A_Green", a_g)
    ml.set_scalar_parameter_value(world, mpc, "B_Red", b_r)
    ml.set_scalar_parameter_value(world, mpc, "B_Yellow", b_y)
    ml.set_scalar_parameter_value(world, mpc, "B_Green", b_g)
    ml.set_scalar_parameter_value(world, mpc, "PedA_Red", pa_r)
    ml.set_scalar_parameter_value(world, mpc, "PedA_Green", pa_g)
    ml.set_scalar_parameter_value(world, mpc, "PedB_Red", pb_r)
    ml.set_scalar_parameter_value(world, mpc, "PedB_Green", pb_g)
    ml.set_scalar_parameter_value(world, mpc, "EmissiveBoost", boost)

out_dir = r"D:\SektorC\Screenshots\ge70"
os.makedirs(out_dir, exist_ok=True)

rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)
cap_actor = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
cap_comp = cap_actor.capture_component2d
cap_comp.texture_target = rt
cap_comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cap_comp.capture_every_frame = False
cap_comp.capture_on_movement = False
cap_comp.fov_angle = 52.0

def snap(cam_loc, target_loc, filename):
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, target_loc)
    cap_actor.set_actor_location_and_rotation(cam_loc, rot, False, True)
    cap_comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, filename)
    print("CAPTURED:", os.path.join(out_dir, filename))

# Cluster 9 viewed from North-East looking South-West (facing front of Ausleger #48 (A), Standard #47 (B) & Kombi #46 (B))
# Ampel_GTA_48 (Ausleger, A): (-4304.5, -15321.2, 1574.0), yaw=138.2
# Ampel_GTA_46 (Kombi, B):    (-5176.1, -17089.3, 1641.1), yaw=45.5
# Ampel_GTA_47 (Standard, B): (-6515.0, -14846.5, 1622.5), yaw=-131.8
# Ampel_GTA_45 (Ausleger, A): (-7131.6, -16770.0, 1651.9), yaw=-43.0
cam_loc = unreal.Vector(-3500.0, -14500.0, 1920.0)
target_loc = unreal.Vector(-5750.0, -16350.0, 1980.0)

# Shot 1: Daytime, Axis A Green, Axis B Red
set_mpc_phase(0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 18.0)
snap(cam_loc, target_loc, "01_ampel_phase_a_gruen_b_rot.png")

# Shot 2: Dusk, Axis B Red-Yellow (StVO transition!), Axis A Red
if sun_light:
    sun_light.set_actor_rotation(unreal.Rotator(-2.5, orig_sun_rot.yaw, orig_sun_rot.roll), False)
    sun_light.light_component.set_intensity(1.2)
if dn_mpc:
    unreal.MaterialLibrary.set_scalar_parameter_value(world, dn_mpc, "NightFactor", 0.78)
set_mpc_phase(1, 0, 0, 1, 1, 0, 1, 0, 1, 0, 26.0)
snap(cam_loc, target_loc, "02_ampel_phase_rotgelb_daemmerung.png")

# Cleanup & restore original state!
cap_actor.destroy_actor()
if sun_light:
    sun_light.set_actor_rotation(orig_sun_rot, False)
    sun_light.light_component.set_intensity(orig_sun_int)
if dn_mpc:
    unreal.MaterialLibrary.set_scalar_parameter_value(world, dn_mpc, "NightFactor", 0.0)
set_mpc_phase(0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 15.0)

# Verify 0 dirty packages (save if sun restore dirtied map)
dirty_post = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps_post = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
if len(dirty_post) > 0 or len(dirty_maps_post) > 0:
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    dirty_post = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
    dirty_maps_post = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print("FINAL_DIRTY:", len(dirty_post), "FINAL_DIRTY_MAPS:", len(dirty_maps_post))

