import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
mel = unreal.MaterialEditingLibrary

PACKAGE_DIR = "/Game/SektorC/Materials/Ampeln_Live"
mpc = unreal.EditorAssetLibrary.load_asset(f"{PACKAGE_DIR}/MPC_TrafficLights")
dn_mpc = unreal.EditorAssetLibrary.load_asset("/Game/SektorC/Materials/MPC_DayNight")

# Refine pure ACES-friendly German StVO signal colors (saturated red/amber/emerald, no white blowout)
COLOR_RED = unreal.LinearColor(1.0, 0.004, 0.001, 1.0)
COLOR_YELLOW = unreal.LinearColor(1.0, 0.34, 0.0, 1.0)
COLOR_GREEN = unreal.LinearColor(0.0, 0.85, 0.20, 1.0)

color_map = {
    "MI_Ampel_A_Rot": COLOR_RED,
    "MI_Ampel_B_Rot": COLOR_RED,
    "MI_Ampel_PedA_Rot": COLOR_RED,
    "MI_Ampel_PedB_Rot": COLOR_RED,
    "MI_Ampel_A_Gelb": COLOR_YELLOW,
    "MI_Ampel_B_Gelb": COLOR_YELLOW,
    "MI_Ampel_A_Gruen": COLOR_GREEN,
    "MI_Ampel_B_Gruen": COLOR_GREEN,
    "MI_Ampel_PedA_Gruen": COLOR_GREEN,
    "MI_Ampel_PedB_Gruen": COLOR_GREEN,
}

for mi_name, col in color_map.items():
    mi = unreal.EditorAssetLibrary.load_asset(f"{PACKAGE_DIR}/{mi_name}")
    if mi:
        mel.set_material_instance_vector_parameter_value(mi, "SignalColor", col)
        mel.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi, False)

# Update MPC default EmissiveBoost to 8.0 (crisp saturated day look)
params = list(mpc.get_editor_property("scalar_parameters"))
for p in params:
    if str(p.get_editor_property("parameter_name")) == "EmissiveBoost":
        p.set_editor_property("default_value", 8.0)
mpc.set_editor_property("scalar_parameters", params)
mpc.modify()
unreal.EditorAssetLibrary.save_loaded_asset(mpc, False)

# Capture refined screenshots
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

cam_loc = unreal.Vector(-3500.0, -14500.0, 1920.0)
target_loc = unreal.Vector(-5750.0, -16350.0, 1980.0)

# Shot 1: Daytime, Axis A Green, Axis B Red
set_mpc_phase(0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 8.0)
snap(cam_loc, target_loc, "01_ampel_phase_a_gruen_b_rot.png")

# Shot 2: Dusk, Axis A Red-Yellow (authentic German StVO transition!), Axis B Red
if sun_light:
    sun_light.set_actor_rotation(unreal.Rotator(-2.5, orig_sun_rot.yaw, orig_sun_rot.roll), False)
    sun_light.light_component.set_intensity(1.2)
if dn_mpc:
    unreal.MaterialLibrary.set_scalar_parameter_value(world, dn_mpc, "NightFactor", 0.78)
set_mpc_phase(1, 1, 0, 1, 0, 0, 1, 0, 1, 0, 11.5)
snap(cam_loc, target_loc, "02_ampel_phase_rotgelb_daemmerung.png")

# Restore clean state
cap_actor.destroy_actor()
if sun_light:
    sun_light.set_actor_rotation(orig_sun_rot, False)
    sun_light.light_component.set_intensity(orig_sun_int)
if dn_mpc:
    unreal.MaterialLibrary.set_scalar_parameter_value(world, dn_mpc, "NightFactor", 0.0)
set_mpc_phase(0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 8.0)

# Save all dirty packages and verify 0 dirty
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_post = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps_post = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print("FINAL_DIRTY:", len(dirty_post), "FINAL_DIRTY_MAPS:", len(dirty_maps_post))

