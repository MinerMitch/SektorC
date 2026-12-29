
import unreal, os, json, math, time

t0 = time.time()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdfl = unreal.SubobjectDataBlueprintFunctionLibrary
world = ues.get_editor_world()

DEST_REQ  = "/Game/SektorC/Requisiten/Winter_v2"
CURB_JSON = r"D:\SektorC\Scripts\ge69\curb_candidates.json"

sm_snow_a = unreal.load_asset(f"{DEST_REQ}/SM_Schneewall_Bordstein_A")
sm_snow_b = unreal.load_asset(f"{DEST_REQ}/SM_Schneewall_Bordstein_B")
assert sm_snow_a and sm_snow_b, "Missing snowbank meshes"

# Remove any old snowbank actor
for a in list(eas.get_all_level_actors()):
    if a.get_actor_label() in ("SektorC_Schneewaelle_Bordstein", "HISM_Schneewall_Bordstein"):
        eas.destroy_actor(a)

sb_actor = eas.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(0, 0, 0))
sb_actor.set_actor_label("HISM_Schneewall_Bordstein")
sb_actor.set_folder_path("SektorC/Winter_v2")

# Create a SceneComponent root first via SubobjectDataSubsystem
handles = sds.k2_gather_subobject_data_for_instance(sb_actor)
root_handle = handles[0]

def add_hism_subobject(parent_handle, mesh):
    params = unreal.AddNewSubobjectParams()
    params.set_editor_property("parent_handle", parent_handle)
    params.set_editor_property("new_class", unreal.HierarchicalInstancedStaticMeshComponent)
    sub_handle, fail_reason = sds.add_new_subobject(params)
    assert sdfl.is_handle_valid(sub_handle), f"Failed to add HISM subobject: {fail_reason}"
    sub_data = sdfl.get_data(sub_handle)
    hism = sdfl.get_object_for_blueprint(sub_data, None) if hasattr(sdfl, "get_object_for_blueprint") else sdfl.get_object(sub_data)
    if hism is None:
        hism = sdfl.get_object(sub_data)
    hism.set_static_mesh(mesh)
    hism.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
    hism.set_cast_shadow(True)
    hism.set_cull_distances(0, 18000)
    return hism, sub_handle

hism_a, h_a = add_hism_subobject(root_handle, sm_snow_a)
# Attach B to A (which became root)
hism_b, h_b = add_hism_subobject(h_a, sm_snow_b)

with open(CURB_JSON, "r", encoding="utf-8") as fp:
    candidates = json.load(fp)

def trace_z(x, y, z_hint):
    start = unreal.Vector(x, y, z_hint + 180.0)
    end   = unreal.Vector(x, y, z_hint - 260.0)
    hit = unreal.SystemLibrary.line_trace_single(
        world, start, end,
        unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
        True, [], unreal.DrawDebugTrace.NONE, True
    )
    if hit and hit.to_tuple()[0]:
        return float(hit.to_tuple()[4].z)
    return None

xfs_a = []
xfs_b = []
skipped_trace = 0
skipped_slope = 0

for c in candidates:
    x, y, z_hint = c["x"], c["y"], c["z"]
    tx, ty = c["tx"], c["ty"]
    half_len = 165.0 if c["variant"] == "A" else 130.0

    zc = trace_z(x, y, z_hint)
    z1 = trace_z(x - tx * half_len, y - ty * half_len, z_hint)
    z2 = trace_z(x + tx * half_len, y + ty * half_len, z_hint)
    if zc is None or z1 is None or z2 is None:
        skipped_trace += 1
        continue
    dz = z2 - z1
    z_mid = 0.5 * (z1 + z2)
    if abs(dz) > 55.0 or abs(zc - z_mid) > 18.0:
        skipped_slope += 1
        continue

    pitch_deg = math.degrees(math.atan2(dz, 2.0 * half_len))
    z_place = min(zc, z_mid) - 2.0
    xf = unreal.Transform(
        location=unreal.Vector(x, y, z_place),
        rotation=unreal.Rotator(pitch=pitch_deg, yaw=c["yaw"], roll=0.0),
        scale=unreal.Vector(c["sx"], c["sy"], c["sz"])
    )
    if c["variant"] == "A":
        xfs_a.append(xf)
    else:
        xfs_b.append(xf)

if xfs_a:
    hism_a.add_instances(xfs_a, False, True)
if xfs_b:
    hism_b.add_instances(xfs_b, False, True)

print(f"[SNOWBANKS] Placed A={len(xfs_a)}, B={len(xfs_b)}, TOTAL={len(xfs_a)+len(xfs_b)} (skipped_trace={skipped_trace}, skipped_slope={skipped_slope}) in {time.time()-t0:.1f}s")

# Save all dirty packages & level BEFORE capturing shots
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"[SAVED] DIRTY_CHECK: content={len(dirty_c)}, maps={len(dirty_m)}")

# ==============================================================================
# CAPTURE 3 VERIFICATION SCREENSHOTS via SceneCapture2D
# ==============================================================================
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

curb_pt = unreal.Vector(-38733.3, 7223.6, 2179.0)
fwd     = unreal.Vector(0.476, 0.879, 0.0)
right   = unreal.Vector(0.879, -0.476, 0.0)

# Shot 1 (Day): Street level looking along Salzstrasse curb: 3D snowbanks, Mafia-2 wet tire-track road, granite curb, damp building bases
shoot(
    "01_strasse_schneewaelle_matsch.png",
    curb_pt + fwd * 360.0 - right * 750.0 + unreal.Vector(0, 0, 220.0),
    curb_pt + fwd * 140.0 + right * 550.0 + unreal.Vector(0, 0, 110.0)
)

# Shot 3 (Day Overview): Elevated street corridor showing buildings, snowbanks, smooth retaining walls & snowy roofs
shoot(
    "03_uebersicht_realismus.png",
    curb_pt + fwd * 520.0 - right * 1650.0 + unreal.Vector(0, 0, 680.0),
    curb_pt + fwd * 120.0 + right * 900.0 + unreal.Vector(0, 0, 340.0)
)

# Shot 2 (Dusk/Night): Temporarily set dusk/night via DayNightManager & MPC_DayNight, capture, then restore cleanly!
dn_mgr = None
for a in eas.get_all_level_actors():
    if a.get_actor_label() == "SektorC_DayNightManager":
        dn_mgr = a
        break

mpc_dn = unreal.load_asset("/Game/SektorC/Materials/MPC_DayNight")
orig_time = None
orig_nf = unreal.MaterialLibrary.get_scalar_parameter_value(world, mpc_dn, "NightFactor") if mpc_dn else 0.0
if dn_mgr:
    orig_time = dn_mgr.get_editor_property("time_of_day_hours")
    dn_mgr.set_time_of_day(20.5)
    dn_mgr.apply_lighting_for_current_time()
if mpc_dn:
    unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc_dn, "NightFactor", 0.92)

shoot(
    "02_fenster_daemmerung_nacht.png",
    curb_pt + fwd * 950.0 - right * 900.0 + unreal.Vector(0, 0, 380.0),
    curb_pt - fwd * 550.0 + right * 200.0 + unreal.Vector(0, 0, 480.0)
)

# Restore original daytime state immediately
if dn_mgr and orig_time is not None:
    dn_mgr.set_time_of_day(orig_time)
    dn_mgr.apply_lighting_for_current_time()
if mpc_dn:
    unreal.MaterialLibrary.set_scalar_parameter_value(world, mpc_dn, "NightFactor", orig_nf)

eas.destroy_actor(cap_actor)

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"[FINAL] DIRTY_CHECK: content={len(dirty_c)}, maps={len(dirty_m)} (elapsed {time.time()-t0:.1f}s)")

