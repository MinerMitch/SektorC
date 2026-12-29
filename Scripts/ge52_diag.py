
import unreal, json, os, math

sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eal = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary

world = les.get_editor_world()
print("WORLD:", world.get_name() if world else None)
all_worlds = [w.get_name() for w in unreal.EditorLevelLibrary.get_all_level_actors()] if False else []
# Check PIE
pie_worlds = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_pie() if hasattr(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem), "is_in_pie") else "unknown"
print("IS_IN_PIE:", pie_worlds)

actors = sub.get_all_level_actors()
print("TOTAL_ACTORS:", len(actors))

interesting_keywords = ("gebaeude", "dach", "daecher", "fassade", "landmark", "schule", "netto", "strasse", "treppe", "stair", "step", "karte_v5", "requisit", "kamin", "schornstein", "sockel")
seen_meshes = {}

print("\n=== RELEVANT ACTORS & MESHES ===")
for a in actors:
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    smc = a.get_component_by_class(unreal.StaticMeshComponent)
    sm = smc.static_mesh if smc else None
    sm_name = sm.get_name() if sm else ""
    sm_path = sm.get_path_name() if sm else ""
    hay = (lbl + " " + sm_name + " " + sm_path).lower()
    if any(k in hay for k in interesting_keywords):
        if sm and sm_path not in seen_meshes:
            bs = sm.get_editor_property("body_setup")
            ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"
            agg = bs.get_editor_property("agg_geom") if bs else None
            agg_info = {}
            if agg:
                agg_info = {
                    "box": len(agg.get_editor_property("box_elems")),
                    "sphere": len(agg.get_editor_property("sphere_elems")),
                    "capsule": len(agg.get_editor_property("sphyl_elems")),
                    "convex": len(agg.get_editor_property("convex_elems")),
                }
            ns = sm.get_editor_property("nanite_settings")
            nanite_info = {
                "enabled": ns.get_editor_property("enabled"),
                "fallback_pct": round(ns.get_editor_property("fallback_percent_triangles"), 4),
                "fallback_err": round(ns.get_editor_property("fallback_relative_error"), 4),
                "fallback_target": str(ns.get_editor_property("fallback_target")) if hasattr(ns, "fallback_target") else "?",
            }
            prof = smc.get_collision_profile_name()
            c_en = str(smc.get_collision_enabled())
            step_up = str(smc.get_editor_property("can_character_step_up_on"))
            wso = smc.get_editor_property("walkable_slope_override")
            wso_info = f"{wso.walkable_slope_behavior}:{wso.walkable_slope_angle}" if wso else "None"
            mats = []
            for i in range(smc.get_num_materials()):
                m = smc.get_material(i)
                mats.append(m.get_path_name() if m else "None")
            loc = a.get_actor_location()
            seen_meshes[sm_path] = True
            print(f"ACTOR={lbl} | MESH={sm_name} | PATH={sm_path}")
            print(f"  LOC=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) | CTF={ctf} | AGG={agg_info} | NANITE={nanite_info}")
            print(f"  COMP: prof={prof} en={c_en} stepUp={step_up} slope={wso_info}")
            if "daecher" in hay or "schule" in hay or "fassaden" in hay or "strassen" in hay:
                print(f"  MATS({len(mats)}): {mats}")

print("\n=== INSPECT ROOF & CHIMNEY MATERIALS ===")
for mp in ["/Game/SektorC/Map/Gebaeude_v6/Materials/M_Gebaeude_v6_PBR", "/Game/SektorC/Materials/M_Gebaeude_v6_PBR"]:
    if eal.does_asset_exist(mp):
        print("FOUND MASTER MAT:", mp)
        m = eal.load_asset(mp)
        print("  ScalarParams:", mel.get_scalar_parameter_names(m))
        print("  VectorParams:", mel.get_vector_parameter_names(m))
        print("  TextureParams:", mel.get_texture_parameter_names(m))
        # Inspect expressions
        exprs = mel.get_material_expressions(m) if hasattr(mel, "get_material_expressions") else []
        print("  NumExpressions:", len(exprs))

# Check all materials on SM_Gebaeude_v6_Daecher
daecher_sm = eal.load_asset("/Game/SektorC/Map/Gebaeude_v6/SM_Gebaeude_v6_Daecher")
if not daecher_sm:
    # search
    assets = eal.list_assets("/Game/SektorC", recursive=True)
    for ap in assets:
        if "daecher" in ap.lower() or "m_gebaeude" in ap.lower() or "kamin" in ap.lower():
            print("  ASSET:", ap)
else:
    print("LOADED SM_Gebaeude_v6_Daecher, num_sections:", daecher_sm.get_num_sections(0))
    for i in range(10):
        mat = daecher_sm.get_material(i)
        if not mat: break
        print(f"  Slot {i}: {mat.get_path_name()} ({mat.get_class().get_name()})")
        if isinstance(mat, unreal.MaterialInstance):
            par = mat.get_editor_property("parent")
            print(f"    Parent: {par.get_path_name() if par else None}")
            for p in mat.get_editor_property("scalar_parameter_values"):
                print(f"    Scalar {p.parameter_info.name} = {p.parameter_value}")
            for p in mat.get_editor_property("texture_parameter_values"):
                print(f"    Tex {p.parameter_info.name} = {p.parameter_value.get_path_name() if p.parameter_value else None}")
