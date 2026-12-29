import unreal, os, math

ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.scan_paths_synchronous(["/Game/MetaHumans"], force_rescan=True)

# Cap all MetaHuman textures to 1024 px for RTX 3060 6 GB VRAM safety
mh_assets = ar.get_assets_by_path("/Game/MetaHumans", recursive=True)
print("METAHUMAN_ASSETS_FOUND:", len(mh_assets))
capped = 0
for a in mh_assets:
    if str(a.asset_class_path.asset_name) == "Texture2D":
        t = a.get_asset()
        if not t:
            continue
        sx = t.blueprint_get_size_x()
        sy = t.blueprint_get_size_y()
        mts = t.get_editor_property("max_texture_size")
        if max(sx, sy) > 1024 and (mts == 0 or mts > 1024):
            t.set_editor_property("max_texture_size", 1024)
            unreal.EditorAssetLibrary.save_loaded_asset(t, only_if_is_dirty=True)
            capped += 1
print("METAHUMAN_TEXTURES_CAPPED_1024:", capped)

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ed_sub.get_editor_world()

# Remove previous if re-running
for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() == "SC_MetaHuman_LukasRichter":
        actor_sub.destroy_actor(a)

# Spawn BP_Kellan cleanly on Salzstrasse 37 sidewalk right next to the red SportsCar & Offroad Patrol
kellan_bp = "/Game/MetaHumans/Kellan/BP_Kellan"
bp_cls = unreal.EditorAssetLibrary.load_blueprint_class(kellan_bp)
print("LOADED_KELLAN_CLASS:", bp_cls)

# Sidewalk spot near BP_Auto_Salzstrasse37 (-16181, -7222, 1932) -> (-16050, -7090)
tx, ty = -16050.0, -7090.0
hit = unreal.SystemLibrary.line_trace_single(
    world,
    unreal.Vector(tx, ty, 2500.0),
    unreal.Vector(tx, ty, 1200.0),
    unreal.TraceTypeQuery.ECC_VISIBILITY,
    True,
    [],
    unreal.DrawDebugTrace.NONE,
    True
)
tz = hit.to_tuple()[4].z + 2.0 if hit else 1915.0
mh_actor = None
if bp_cls:
    mh_actor = actor_sub.spawn_actor_from_class(bp_cls, unreal.Vector(tx, ty, tz), unreal.Rotator(0.0, 0.0, -130.0))
    if mh_actor:
        mh_actor.set_actor_label("SC_MetaHuman_LukasRichter")
        mh_actor.set_folder_path("UE5_AAA_Upgrade/MetaHumans")
        print("SPAWNED_METAHUMAN:", mh_actor.get_actor_label(), mh_actor.get_actor_location())

# Find a real WildGrass instance location near Schlossteich/Salzstrasse for close-up screenshot
grass_loc = unreal.Vector(-15900.0, -7300.0, 1950.0)
for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() == "HISM_GE123_Roadside_Verge_Grass":
        for h in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            cnt = h.get_instance_count()
            best_d = 1e18
            for idx in range(0, cnt, 25):
                xf = h.get_instance_transform(idx, world_space=True)
                p = xf.translation
                d = (p.x + 16181.0)**2 + (p.y + 7222.0)**2
                if d < best_d:
                    best_d = d
                    grass_loc = p
            print(f"NEAREST_WILDGRASS_TO_START: ({grass_loc.x:.1f}, {grass_loc.y:.1f}, {grass_loc.z:.1f}) dist={math.sqrt(best_d)/100.0:.1f}m")

# Save dirty packages
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)

# Full Material-Slot QA
total_slots = 0
bad_slots = []
for a in actor_sub.get_all_level_actors():
    for comp in a.get_components_by_class(unreal.MeshComponent):
        for idx in range(comp.get_num_materials()):
            total_slots += 1
            m = comp.get_material(idx)
            mname = m.get_name() if m else "NONE"
            if m is None or "WorldGridMaterial" in mname or "DefaultMaterial" in mname:
                bad_slots.append((a.get_actor_label(), comp.get_name(), idx, mname))
print(f"QA_MATERIALS: total_slots={total_slots} bad_slots={len(bad_slots)}")
for b in bad_slots[:10]:
    print("  BAD:", b)

# Capture 3 crisp verification screenshots via SceneCapture2D
out_dir = "D:/SektorC/Screenshots/ge124"
os.makedirs(out_dir, exist_ok=True)
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)

def look_at_rot(src, dst):
    dx = dst.x - src.x
    dy = dst.y - src.y
    dz = dst.z - src.z
    yaw = math.degrees(math.atan2(dy, dx))
    horiz = math.hypot(dx, dy)
    pitch = math.degrees(math.atan2(dz, horiz))
    return unreal.Rotator(0.0, pitch, yaw)

mh_pos = mh_actor.get_actor_location() if mh_actor else unreal.Vector(tx, ty, tz)
shots = [
    ("03_metahuman_lukas_closeup.png", unreal.Vector(mh_pos.x - 160.0, mh_pos.y - 160.0, mh_pos.z + 145.0), unreal.Vector(mh_pos.x, mh_pos.y, mh_pos.z + 125.0)),
    ("04_salzstrasse_aaa_overview.png", unreal.Vector(-15650.0, -6800.0, 2180.0), unreal.Vector(-16020.0, -7280.0, 1980.0)),
    ("05_megascans_wildgrass_closeup.png", unreal.Vector(grass_loc.x + 180.0, grass_loc.y + 180.0, grass_loc.z + 110.0), unreal.Vector(grass_loc.x, grass_loc.y, grass_loc.z + 25.0)),
]

cap = actor_sub.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0,0,0), unreal.Rotator(0,0,0))
comp = cap.capture_component2d
comp.texture_target = rt
comp.capture_source = unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR
comp.capture_every_frame = False
comp.capture_on_movement = False
comp.fov_angle = 65.0

for fname, loc, tgt in shots:
    cap.set_actor_location_and_rotation(loc, look_at_rot(loc, tgt), False, True)
    comp.capture_scene()
    unreal.RenderingLibrary.export_render_target(world, rt, out_dir, fname)

actor_sub.destroy_actor(cap)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("QA_IN_PIE:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("QA_DIRTY_MAPS:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
print("QA_DIRTY_CONTENT:", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))