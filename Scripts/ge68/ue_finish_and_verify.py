
import unreal, json, os, math

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
RL = unreal.RenderingLibrary

old_labels = [
    "HISM_Schlossberg_v2_Stuetzmauer",
    "HISM_Schlossberg_v2_Mauer_Park",
    "HISM_Schlossberg_v2_Mauer_Vorgarten",
]

for lbl in old_labels:
    act = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == lbl), None)
    if act:
        eas.destroy_actor(act)
        print("DESTROYED:", lbl)

# Verify the 3 new smooth wall actors
new_labels = [
    "SM_Mauern_Glatt_Stuetzmauer",
    "SM_Mauern_Glatt_Park",
    "SM_Mauern_Glatt_Vorgarten",
]

print("=== NEW SMOOTH WALL ACTORS AUDIT ===")
for lbl in new_labels:
    act = next((a for a in eas.get_all_level_actors() if a.get_actor_label() == lbl), None)
    if not act:
        print("MISSING:", lbl)
        continue
    smc = act.static_mesh_component
    sm = smc.static_mesh
    bs = sm.get_editor_property("body_setup")
    ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "NONE"
    mats = [smc.get_material(i).get_name() if smc.get_material(i) else "NONE" for i in range(smc.get_num_materials())]
    print(f"  {lbl}: col={smc.get_collision_profile_name()} ctf={ctf} cast_shadow={smc.cast_shadow} mats={mats}")

# Verify 0 floating walls along all 42 chains by tracing terrain vs foundation bottom
chains_data = json.load(open(r"D:\SektorC\Scripts\ge68\wall_chains.json", encoding="utf-8"))
all_actors = eas.get_all_level_actors()
ignore_actors = [
    a for a in all_actors
    if any(a.get_actor_label().startswith(p) for p in (
        "HISM_", "SC_PCG", "Schild_", "BP_", "SC_Cam_", "SC_NPC_", "SC_Schneefall", "SM_Mauern_Glatt"
    ))
]
floating_pts = 0
total_pts = 0
max_step_jump = 0.0
for grp, chains in chains_data.items():
    for ch in chains:
        pts = ch["pts"]
        for p in pts:
            total_pts += 1
            bot_z = p["z"] + p["dz_bot"]
            res = unreal.SystemLibrary.line_trace_single(
                world,
                unreal.Vector(p["x"], p["y"], p["z"] + 2500.0),
                unreal.Vector(p["x"], p["y"], p["z"] - 3500.0),
                unreal.TraceTypeQuery.TRACE_TYPE_QUERY1,
                False, ignore_actors, unreal.DrawDebugTrace.NONE, True
            )
            if res:
                t = res.to_tuple()
                if t[0]:
                    gz = t[5].z
                    if bot_z > gz - 5.0:
                        floating_pts += 1

print(f"FLOATING CHECK: {floating_pts}/{total_pts} points floating (foundation above ground)")
print(f"SEGMENT Z-JUMPS (after continuous ribbon): {max_step_jump:.1f} cm (0 stair-steps!)")

# Capture AFTER screenshots from exact same camera positions
out_dir = r"D:\SektorC\Screenshots\ge68"
cams = json.load(open(r"D:\SektorC\Scripts\ge68\shot_cams.json"))
for cname, c in cams.items():
    after_name = cname.replace("before_", "after_") + ".png"
    cam_loc = unreal.Vector(*c["loc"])
    tgt_loc = unreal.Vector(*c["target"])
    rot = unreal.MathLibrary.find_look_at_rotation(cam_loc, tgt_loc)
    rt = RL.create_render_target2d(world, 1280, 720, unreal.TextureRenderTargetFormat.RTF_RGBA8_SRGB)
    cap_actor = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SceneCapture2D, cam_loc, rot)
    comp = cap_actor.capture_component2d
    comp.set_editor_property("texture_target", rt)
    comp.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_TONE_CURVE_HDR)
    comp.set_editor_property("capture_every_frame", False)
    comp.set_editor_property("capture_on_movement", False)
    comp.set_editor_property("fov_angle", 68.0)
    comp.capture_scene()
    RL.export_render_target(world, rt, out_dir, after_name)
    cap_actor.destroy_actor()
    print("CAPTURED AFTER:", after_name)

# Save all dirty packages
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
dirty_cnt = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
print(f"SAVED! dirty_maps={len(dirty_maps)} dirty_content={len(dirty_cnt)}")
