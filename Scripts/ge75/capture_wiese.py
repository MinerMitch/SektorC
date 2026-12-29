
import unreal, os

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = actor_sub.get_all_level_actors()

ppv = None
for a in actors:
    cls = a.get_class().get_name()
    lbl = a.get_actor_label()
    if cls == "PostProcessVolume" and ("Noir" in lbl or a.unbound):
        ppv = a
    elif cls == "SceneCapture2D":
        a.destroy_actor()

# Helper: vertical line trace to find exact ground height & hit actor
def trace_ground(x, y):
    start = unreal.Vector(x, y, 8000.0)
    end   = unreal.Vector(x, y, -2000.0)
    hit = unreal.SystemLibrary.line_trace_single(
        world, start, end,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        False, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit:
        h_loc = hit.to_tuple()[4]
        h_nrm = hit.to_tuple()[5]
        h_act = hit.to_tuple()[9]
        lbl = h_act.get_actor_label() if h_act else "None"
        return h_loc, h_nrm, lbl
    return None, None, None

# Probe around Schlossberg park & Schlossteich to pick unobstructed meadow + road transition & wide meadow overview
probes = [
    (-3500, -14500), (-2000, -12000), (1500, -9000), (3500, -8500),
    (5000, -8000), (0, -6000), (-8000, -12000), (-12000, -8000),
    (-10000, 5000), (-15000, 10000), (8000, 5000), (12000, -5000),
    (-4800, -15500), (-4200, -13000), (-6000, -14000), (2000, -11000),
]
for px, py in probes:
    loc, nrm, lbl = trace_ground(px, py)
    if loc:
        print(f"PROBE ({px},{py}): Z={loc.z:.0f} Nz={nrm.z:.2f} actor={lbl}")

out_dir = r"D:\SektorC\Screenshots\ge75"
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

# Pick best close-up near Schlossberg park/slope + road edge
# First check near (-2000, -12000) / (1500, -9000)
p1_loc, _, _ = trace_ground(-4200, -13000)
z1 = p1_loc.z if p1_loc else 1850.0
cam1 = unreal.Vector(-3500.0, -14300.0, z1 + 220.0)
tgt1 = unreal.Vector(-4300.0, -12600.0, z1 - 30.0)
snap(cam1, tgt1, "01_wiese_nah.png")

# Shot 2: Elevated overview over Schlossberg / park meadows for anti-tiling check
p2_loc, _, _ = trace_ground(1500, -9000)
z2 = p2_loc.z if p2_loc else 1500.0
cam2 = unreal.Vector(-1800.0, -13500.0, z2 + 1650.0)
tgt2 = unreal.Vector(4500.0, -6500.0, z2 - 200.0)
snap(cam2, tgt2, "02_wiese_uebersicht.png")

cap_actor.destroy_actor()
