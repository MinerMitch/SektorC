
import unreal

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ls_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)

gw = ues.get_game_world()
ew = ues.get_editor_world()
print("EDITOR_WORLD:", ew.get_path_name() if ew else "NONE", "| GAME_WORLD(PIE):", gw.get_path_name() if gw else "NONE")

if not ew and not gw:
    print("Loading /Game/SektorC/Maps/L_Schlossberg ...")
    ls_sub.load_level("/Game/SektorC/Maps/L_Schlossberg")
    ew = ues.get_editor_world()
    print("AFTER LOAD EDITOR_WORLD:", ew.get_path_name() if ew else "NONE")

if ew:
    rt = unreal.load_asset("/Game/SektorC/Materials/RT_SnowTracks")
    mpc = unreal.load_asset("/Game/SektorC/Materials/MPC_SnowTracks")
    actors = eas.get_all_level_actors()
    print("ACTORS_BEFORE:", len(actors))
    print("  DayNight:", sum(1 for a in actors if a.get_class().get_name() == "SektorCDayNightManager"))
    print("  Informants:", sum(1 for a in actors if a.get_class().get_name() == "SektorCInformantNPC"))
    print("  Cameras:", sum(1 for a in actors if a.get_class().get_name() == "SektorCSurveillanceCamera"))

    mgr = None
    for a in actors:
        if a.get_class().get_name() == "SektorCSnowTrackManager":
            mgr = a
            break
    if not mgr:
        mgr = eas.spawn_actor_from_class(unreal.SektorCSnowTrackManager, unreal.Vector(-16046.0, -7234.0, 1950.0), unreal.Rotator(0, 0, 0))
        print("SPAWNED:", mgr)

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

        unreal.RenderingLibrary.clear_render_target2d(ew, rt, unreal.LinearColor(0.0, 0.0, 0.0, 1.0))
        mgr.stamp_test_pattern_at(unreal.Vector(-16046.0, -7234.0, 1906.0))
        print("TEST_STAMP_OK")
        mgr.clear_all_tracks()
        print("CLEAR_TRACKS_OK")

        ls_sub.save_current_level()
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
        dirty_c = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()
        dirty_m = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
        print(f"SAVED! DIRTY_CONTENT={len(dirty_c)}, DIRTY_MAPS={len(dirty_m)}, ACTORS_AFTER={len(eas.get_all_level_actors())}")
