
import unreal, os, json, math

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = ues.get_editor_world()

out_dir = r"D:\SektorC\Screenshots\ge74"
os.makedirs(out_dir, exist_ok=True)

# Find PPV
ppv = None
for a in eas.get_all_level_actors():
    if a.get_class().get_name() == "PostProcessVolume":
        ppv = a
        break

# Find curb candidates near (-3500, -14500) to get exact street-level building/curb coordinates
with open(r"D:\SektorC\Scripts\ge69\curb_candidates.json", "r") as fp:
    cands = json.load(fp)
cands_near = sorted(cands, key=lambda c: math.hypot(c["x"] - (-4500.0), c["y"] - (-15500.0)))
print("CURBS NEAR (-4500, -15500):")
for c in cands_near[:10]:
    print(f"  pos=({c['x']:.0f},{c['y']:.0f},{c['z']:.0f}) n=({c['nx']:.2f},{c['ny']:.2f})")

rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
cap_actor = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 0))
cap_comp = cap_actor.capture_component2d
cap_comp.texture_target = rt
cap_comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR
cap_comp.capture_every_frame = False
cap_comp.capture_on_movement = False
cap_comp.fov_angle = 60.0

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

# Shot 1: Looking at side A (North-West side of street) showing facade, corner, windows, curb
snap(unreal.Vector(-4200.0, -15100.0, 1920.0), unreal.Vector(-5200.0, -14200.0, 2050.0), "before_01_seiteA.png")
# Shot 2: From same street looking 180 deg opposite to side B (South-East side of street) showing facade, corner, windows, curb
snap(unreal.Vector(-4800.0, -15400.0, 1920.0), unreal.Vector(-3800.0, -16300.0, 2050.0), "before_02_seiteB.png")
# Shot 3: Street view down Salzstrasse showing both sides + curbs close up
snap(unreal.Vector(-3500.0, -14500.0, 1880.0), unreal.Vector(-5800.0, -16400.0, 1820.0), "before_03_strasse_bordstein.png")

cap_actor.destroy_actor()
