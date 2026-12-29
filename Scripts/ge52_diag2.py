
import unreal

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
lvl_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
act_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

ed_w = les.get_editor_world()
gm_w = les.get_game_world()
print("EDITOR_WORLD:", ed_w.get_path_name() if ed_w else None)
print("GAME_WORLD:", gm_w.get_path_name() if gm_w else None)
print("CURRENT_LEVEL:", lvl_sub.get_current_level().get_path_name() if lvl_sub.get_current_level() else None)
print("IS_IN_PIE:", bool(gm_w))

# List assets under /Game/SektorC
assets = eal.list_assets("/Game/SektorC", recursive=True)
print("TOTAL_ASSETS_IN_SEKTORC:", len(assets))
for ap in sorted(assets):
    low = ap.lower()
    if any(k in low for k in ("gebaeude_v6", "daecher", "fassaden", "schlossschule", "netto", "strassen_v6", "treppe", "stair", "karte_v5", "m_gebaeude")):
        print("  ASSET:", ap)

# If editor world is None and not in PIE, load L_Schlossberg? Wait: check first why ed_w is None
w = ed_w or gm_w
if w:
    actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor)
    print("SM_ACTORS_IN_WORLD:", len(actors))
    for a in actors:
        lbl = a.get_actor_label()
        smc = a.static_mesh_component
        sm = smc.static_mesh if smc else None
        sm_name = sm.get_name() if sm else ""
        hay = (lbl + " " + sm_name).lower()
        if any(k in hay for k in ("gebaeude", "dach", "daecher", "fassade", "schule", "netto", "strasse", "treppe", "stair", "step", "karte", "requisit", "sockel")):
            loc = a.get_actor_location()
            prof = smc.get_collision_profile_name()
            c_en = str(smc.get_collision_enabled())
            step_up = str(smc.get_editor_property("can_character_step_up_on"))
            wso = smc.get_editor_property("walkable_slope_override")
            wso_s = f"{wso.walkable_slope_behavior}:{wso.walkable_slope_angle}" if wso else "None"
            bs = sm.get_editor_property("body_setup") if sm else None
            ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"
            ns = sm.get_editor_property("nanite_settings") if sm else None
            nan = f"en={ns.enabled},pct={ns.fallback_percent_triangles:.3f},err={ns.fallback_relative_error:.3f}" if ns else "None"
            print(f"  ACTOR={lbl} | SM={sm_name} | CTF={ctf} | NAN={nan} | PROF={prof} EN={c_en} STEP={step_up} SLOPE={wso_s}")
