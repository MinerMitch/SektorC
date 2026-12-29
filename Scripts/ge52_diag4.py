
import unreal

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = les.get_editor_world() or les.get_game_world()
print("WORLD:", w.get_path_name() if w else None)
print("IS_IN_PIE:", bool(les.get_game_world()))

# List ALL actors with any StaticMeshComponent
all_actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
print("TOTAL_ACTORS:", len(all_actors))

sm_seen = []
for a in all_actors:
    lbl = a.get_actor_label()
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for smc in comps:
        sm = smc.static_mesh
        if not sm: continue
        sm_name = sm.get_name()
        sm_path = sm.get_path_name()
        cls_name = smc.get_class().get_name()
        if "baum" in sm_name.lower() or "gebuesch" in sm_name.lower() or "laterne" in sm_name.lower():
            continue
        loc = a.get_actor_location()
        prof = smc.get_collision_profile_name()
        c_en = str(smc.get_collision_enabled())
        step_up = str(smc.get_editor_property("can_character_step_up_on"))
        wso = smc.get_walkable_slope_override()
        wso_s = f"{wso.walkable_slope_behavior}:{wso.walkable_slope_angle}" if wso else "None"
        bs = sm.get_editor_property("body_setup")
        ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"
        ns = sm.get_editor_property("nanite_settings")
        nan = f"en={ns.enabled},pct={ns.fallback_percent_triangles:.3f},err={ns.fallback_relative_error:.3f}" if ns else "None"
        print(f"ACTOR={lbl} ({cls_name}) | SM={sm_name} | PATH={sm_path}")
        print(f"  LOC=({loc.x:.1f},{loc.y:.1f},{loc.z:.1f}) | CTF={ctf} | NAN={nan}")
        print(f"  PROF={prof} | EN={c_en} | STEP={step_up} | SLOPE={wso_s} | NUM_MATS={smc.get_num_materials()}")
        sm_seen.append((lbl, smc, sm))

print("\n=== MATERIALS ON DAECHER & SCHLOSSSCHULE ===")
mel = unreal.MaterialEditingLibrary
masters_seen = set()
for lbl, smc, sm in sm_seen:
    n = sm.get_name().lower()
    if "daecher" in n or "schlossschule" in n:
        print(f"\n--- {sm.get_name()} ({smc.get_num_materials()} mats) ---")
        for i in range(smc.get_num_materials()):
            mat = smc.get_material(i)
            if not mat: continue
            print(f"  [{i}] {mat.get_path_name()} ({mat.get_class().get_name()})")
            if isinstance(mat, unreal.MaterialInstance):
                par = mat.get_editor_property("parent")
                if par:
                    masters_seen.add(par)
                    print(f"      Parent: {par.get_path_name()}")
                for p in mat.get_editor_property("scalar_parameter_values"):
                    print(f"      Scalar {p.parameter_info.name} = {p.parameter_value}")
                for p in mat.get_editor_property("texture_parameter_values"):
                    print(f"      Tex {p.parameter_info.name} = {p.parameter_value.get_path_name() if p.parameter_value else None}")

print("\n=== MASTER MATERIALS ===")
for m in masters_seen:
    print(f"MASTER: {m.get_path_name()}")
    print("  ScalarParams:", mel.get_scalar_parameter_names(m))
    print("  TextureParams:", mel.get_texture_parameter_names(m))
    # Check if WorldAlignedTexture or TextureCoordinate is used
    for prop in ["base_color", "normal", "roughness"]:
        try:
            node = mel.get_material_property_input_node(m, getattr(unreal.MaterialProperty, "MP_" + prop.upper()))
            print(f"  MP_{prop.upper()} <- {node.get_class().get_name() if node else None} ({node.get_name() if node else None})")
        except Exception as e:
            print(f"  MP_{prop.upper()} err: {e}")
