
import unreal

eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ls_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

world = ues.get_editor_world()
print("WORLD:", world.get_path_name() if world else "NONE")

rt = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")

# Check material statistics / errors
for mp in ["/Game/SektorC/Map/Strassen_v6/Materials/M_Strassen_v6_PBR", "/Game/SektorC/Materials/M_Landscape_SektorC"]:
    m = unreal.load_asset(mp)
    stats = mel.get_statistics(m)
    print(f"MAT {m.get_name()}: VS={stats.num_vertex_shader_instructions}, PS={stats.num_pixel_shader_instructions}, Samplers={stats.num_samplers}")

# Find or spawn SektorC_SnowTrackManager
mgr = None
for a in eas.get_all_level_actors():
    if a.get_class().get_name() == "SektorCSnowTrackManager":
        mgr = a
        break

if not mgr:
    # Try spawn_actor_from_class with rotation too
    mgr = eas.spawn_actor_from_class(unreal.SektorCSnowTrackManager, unreal.Vector(-16046.0, -7234.0, 1950.0), unreal.Rotator(0, 0, 0))
    print("Spawn via EAS:", mgr)

if not mgr:
    # Try EditorLevelLibrary fallback
    mgr = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.SektorCSnowTrackManager, unreal.Vector(-16046.0, -7234.0, 1950.0), unreal.Rotator(0, 0, 0))
    print("Spawn via ELL:", mgr)

if mgr:
    mgr.set_actor_label("SektorC_SnowTrackManager")
    mgr.set_folder_path("05_Winter_Schneefall")
    mgr.set_editor_property("track_render_target", rt)
    mgr.set_editor_property("snow_tracks_mpc", mpc)
    mgr.set_editor_property("track_world_size_cm", 4000.0)
    mgr.set_editor_property("snow_depth_cm", 6.0)
    mgr.set_editor_property("player_step_length_cm", 58.0)
    mgr.set_editor_property("foot_lateral_offset_cm", 13.0)
    mgr.set_editor_property("tire_width_cm", 26.0)
    mgr.set_editor_property("snowfall_fill_time_sec", 105.0)
    mgr.set_editor_property("npc_track_radius_cm", 1800.0)

    # Clear RT cleanly with valid world
    if world:
        unreal.RenderingLibrary.clear_render_target2d(world, rt, unreal.LinearColor(0.0, 0.0, 0.0, 1.0))

    # Test-stamp & clear
    mgr.stamp_test_pattern_at(unreal.Vector(-16046.0, -7234.0, 1906.0))
    print("TEST_STAMP_OK")
    mgr.clear_all_tracks()
    print("CLEAR_TRACKS_OK")

# Save everything and check dirty packages
ls_sub.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
print(f"DIRTY_CONTENT={len(dirty)}, DIRTY_MAPS={len(dirty_maps)}")
print("TOTAL_ACTORS:", len(eas.get_all_level_actors()))
