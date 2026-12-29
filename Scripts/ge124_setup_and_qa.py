import os
import math
import unreal

# Create Content folders
folders = [
    "/Game/SektorC/UE5_AAA_Upgrade",
    "/Game/SektorC/UE5_AAA_Upgrade/MetaHumans",
    "/Game/SektorC/UE5_AAA_Upgrade/GameAnimationSample",
    "/Game/SektorC/UE5_AAA_Upgrade/CitySampleVehicles",
    "/Game/SektorC/UE5_AAA_Upgrade/CitySampleCrowds",
    "/Game/SektorC/UE5_AAA_Upgrade/Vehicles",
]
for f in folders:
    if not unreal.EditorAssetLibrary.does_directory_exist(f):
        unreal.EditorAssetLibrary.make_directory(f)
print("FOLDERS_READY:", len(folders))

# Duplicate BP_VehicleAdvOffroadCar into /Game/SektorC/UE5_AAA_Upgrade/Vehicles/BP_SektorC_Offroad_Patrol
src_bp = "/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar"
dst_bp = "/Game/SektorC/UE5_AAA_Upgrade/Vehicles/BP_SektorC_Offroad_Patrol"
if not unreal.EditorAssetLibrary.does_asset_exist(dst_bp):
    ok = unreal.EditorAssetLibrary.duplicate_asset(src_bp, dst_bp)
    print("DUPLICATED_OFFROAD_BP:", ok)
else:
    print("OFFROAD_BP_ALREADY_EXISTS")

unreal.EditorAssetLibrary.save_asset(dst_bp, only_if_is_dirty=False)

# Place BP_SektorC_Offroad_Patrol cleanly near BP_Auto_Salzstrasse37 (about 5.5m behind/beside along yaw -38.7 deg)
actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ed_sub.get_editor_world()

# Remove existing if re-running
for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() == "BP_SektorC_Offroad_Salzstrasse37":
        actor_sub.destroy_actor(a)

# Reference BP_Auto_Salzstrasse37 at (-16181.4, -7222.6, 1932.0), yaw -38.7
# Offset 550 cm forward/along the curb direction so it sits cleanly behind/in front without overlapping
yaw_rad = math.radians(-38.7)
# Forward vector for yaw -38.7: (cos, sin) = (0.780, -0.625); let's place 620 cm forward along the street
tx = -16181.4 + 620.0 * math.cos(yaw_rad)
ty = -7222.6 + 620.0 * math.sin(yaw_rad)

# Trace ground Z
hit = unreal.SystemLibrary.line_trace_single(
    world,
    unreal.Vector(tx, ty, 2600.0),
    unreal.Vector(tx, ty, 1200.0),
    unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
    True,
    [],
    unreal.DrawDebugTrace.NONE,
    True
)
if hit:
    impact = hit.to_tuple()[4]
    tz = impact.z + 25.0
    print(f"TRACE_HIT: ({impact.x:.1f}, {impact.y:.1f}, {impact.z:.1f}) -> spawn Z={tz:.1f}")
else:
    tz = 1935.0
    print("TRACE_MISS: using fallback Z=1935.0")

bp_class = unreal.EditorAssetLibrary.load_blueprint_class(dst_bp)
spawned = actor_sub.spawn_actor_from_class(bp_class, unreal.Vector(tx, ty, tz), unreal.Rotator(0.0, 0.0, -38.7))
if spawned:
    spawned.set_actor_label("BP_SektorC_Offroad_Salzstrasse37")
    spawned.set_folder_path("UE5_AAA_Upgrade/Vehicles")
    print("SPAWNED_OFFROAD:", spawned.get_actor_label(), spawned.get_actor_location())

# Save level and any dirty content
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("SAVED_ALL_DIRTY")

# Full Material-Slot QA across all actors in L_Schlossberg
total_slots = 0
bad_slots = []
for a in actor_sub.get_all_level_actors():
    for comp in a.get_components_by_class(unreal.MeshComponent):
        num = comp.get_num_materials()
        for idx in range(num):
            total_slots += 1
            m = comp.get_material(idx)
            mname = m.get_name() if m else "NONE"
            if m is None or "WorldGridMaterial" in mname or "DefaultMaterial" in mname:
                bad_slots.append((a.get_actor_label(), comp.get_name(), idx, mname))

print(f"QA_MATERIALS: total_slots={total_slots} bad_slots={len(bad_slots)}")
for b in bad_slots[:10]:
    print("  BAD:", b)

# Check dirty state & PIE
lvl_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print("QA_IN_PIE:", lvl_sub.is_in_play_in_editor())
print("QA_DIRTY_MAPS:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("QA_DIRTY_CONTENT:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))

# Capture 2 verification screenshots of Salzstrasse 37 with both vehicles
shot_dir = r"D:SektorCScreenshotsge124"
os.makedirs(shot_dir, exist_ok=True)

# Shot 1: Overview of Salzstrasse 37 showing both Chaos Vehicles (SportsCar + Offroad Patrol)
cam1_loc = unreal.Vector(-16650.0, -7650.0, 2220.0)
cam1_rot = unreal.Rotator(0.0, -14.0, 18.0)
ed_sub.set_level_viewport_camera_info(cam1_loc, cam1_rot)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, os.path.join(shot_dir, "01_salzstrasse_vehicles.png"))

# Shot 2: Closer hero angle of the new BP_SektorC_Offroad_Patrol + SportsCar
cam2_loc = unreal.Vector(-15350.0, -7200.0, 2120.0)
cam2_rot = unreal.Rotator(0.0, -10.0, -155.0)
ed_sub.set_level_viewport_camera_info(cam2_loc, cam2_rot)
unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, os.path.join(shot_dir, "02_offroad_patrol_closeup.png"))
print("SCREENSHOTS_REQUESTED")