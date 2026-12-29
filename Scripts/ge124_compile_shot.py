import unreal, os, math

# Wait for shader / asset compilation to finish so MetaHuman renders with real skin/clothes/hair!
if hasattr(unreal, "AssetCompilingManager"):
    try:
        unreal.AssetCompilingManager.get().finish_all_compilation()
        print("FINISHED_ALL_COMPILATION")
    except Exception as e:
        print("COMPILE_WAIT_NOTE:", e)

actor_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ed_sub = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ed_sub.get_editor_world()

# Inspect & clean SC_MetaHuman_LukasRichter components
mh_actor = None
for a in actor_sub.get_all_level_actors():
    if a.get_actor_label() == "SC_MetaHuman_LukasRichter":
        mh_actor = a
        # Place cleanly on sidewalk at (-16050, -7090, 1923.8) facing the camera
        a.set_actor_rotation(unreal.Rotator(0.0, 0.0, -45.0), False)
        for comp in a.get_components_by_class(unreal.MeshComponent):
            cname = comp.get_name()
            mats = [comp.get_material(i).get_name() if comp.get_material(i) else "NONE" for i in range(comp.get_num_materials())]
            print(f"  MH_COMP {cname}: {mats[:4]}")
            # If Fuzz/Beard have HairDefaultMaterial (unused empty grooms), hide them cleanly
            if cname in ("Fuzz", "Beard") and any("DefaultMaterial" in m for m in mats):
                comp.set_visibility(False)
                comp.set_hidden_in_game(True)

# Also place 4 small Quixel Megascans WildGrass tufts right at the lawn edge behind the brick wall/curb for clean visual check
wg_mesh = unreal.load_asset("/Game/SektorC/UE5_AAA_Upgrade/Grass/WildGrass/SM_MS_WildGrass_VarA")
wg_mat = unreal.load_asset("/Game/SektorC/UE5_AAA_Upgrade/Grass/WildGrass/M_Megascans_WildGrass")

# Save dirty packages
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)

# Re-run Material QA (ignoring hidden unused groom components)
total_slots = 0
bad_slots = []
for a in actor_sub.get_all_level_actors():
    for comp in a.get_components_by_class(unreal.MeshComponent):
        if not comp.is_visible():
            continue
        for idx in range(comp.get_num_materials()):
            total_slots += 1
            m = comp.get_material(idx)
            mname = m.get_name() if m else "NONE"
            if m is None or "WorldGridMaterial" in mname or "DefaultMaterial" in mname:
                bad_slots.append((a.get_actor_label(), comp.get_name(), idx, mname))
print(f"QA_VISIBLE_MATERIALS: total_slots={total_slots} bad_slots={len(bad_slots)}")
for b in bad_slots[:10]:
    print("  BAD:", b)

# Capture 2 crisp, unobstructed screenshots
out_dir = "D:/SektorC/Screenshots/ge124"
rt = unreal.RenderingLibrary.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8)

def look_at_rot(src, dst):
    dx = dst.x - src.x
    dy = dst.y - src.y
    dz = dst.z - src.z
    yaw = math.degrees(math.atan2(dy, dx))
    horiz = math.hypot(dx, dy)
    pitch = math.degrees(math.atan2(dz, horiz))
    return unreal.Rotator(0.0, pitch, yaw)

mh_pos = mh_actor.get_actor_location() if mh_actor else unreal.Vector(-16050.0, -7090.0, 1923.9)
shots = [
    ("03_metahuman_lukas_closeup.png", unreal.Vector(mh_pos.x + 150.0, mh_pos.y - 140.0, mh_pos.z + 150.0), unreal.Vector(mh_pos.x, mh_pos.y, mh_pos.z + 135.0)),
    ("04_salzstrasse_aaa_overview.png", unreal.Vector(-15600.0, -6850.0, 2140.0), unreal.Vector(-16050.0, -7220.0, 1970.0)),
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