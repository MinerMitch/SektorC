
import unreal

les = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = les.get_editor_world() or les.get_game_world()
lines = []
lines.append(f"WORLD: {w.get_path_name() if w else None}")
lines.append(f"IS_IN_PIE: {bool(les.get_game_world())}")

all_actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
lines.append(f"TOTAL_ACTORS: {len(all_actors)}")

# Group by unique StaticMesh path
by_mesh = {}
for a in all_actors:
    lbl = a.get_actor_label()
    for smc in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = smc.static_mesh
        if not sm: continue
        sm_path = sm.get_path_name()
        if sm_path not in by_mesh:
            by_mesh[sm_path] = (lbl, smc, sm, 1)
        else:
            o = by_mesh[sm_path]
            by_mesh[sm_path] = (o[0], o[1], o[2], o[3] + 1)

lines.append(f"UNIQUE_STATIC_MESHES: {len(by_mesh)}")
keep_kw = ("gebaeude", "dach", "daecher", "fassade", "schule", "netto", "strasse", "treppe", "stair", "step", "karte", "sockel", "detail", "glas", "mauer", "bruecke", "wasser", "gehweg", "platz")
for sm_path, (lbl, smc, sm, cnt) in sorted(by_mesh.items()):
    sm_name = sm.get_name()
    hay = (lbl + " " + sm_name + " " + sm_path).lower()
    if any(k in hay for k in keep_kw):
        prof = smc.get_collision_profile_name()
        c_en = str(smc.get_collision_enabled())
        step_up = str(smc.get_editor_property("can_character_step_up_on"))
        wso = smc.get_walkable_slope_override()
        wso_s = f"{wso.walkable_slope_behavior}:{wso.walkable_slope_angle:.1f}" if wso else "None"
        bs = sm.get_editor_property("body_setup")
        ctf = str(bs.get_editor_property("collision_trace_flag")) if bs else "None"
        ns = sm.get_editor_property("nanite_settings")
        nan = f"en={ns.enabled},pct={ns.fallback_percent_triangles:.3f},err={ns.fallback_relative_error:.3f}" if ns else "None"
        lines.append(f"SM={sm_name} (x{cnt}, lbl={lbl}) | CTF={ctf} | NAN={nan} | PROF={prof} EN={c_en} STEP={step_up} SLOPE={wso_s}")

lines.append("\n=== MATERIALS ON DAECHER & SCHLOSSSCHULE ===")
mel = unreal.MaterialEditingLibrary
masters_seen = set()
for sm_path, (lbl, smc, sm, cnt) in sorted(by_mesh.items()):
    n = sm.get_name().lower()
    if "daecher" in n or "schlossschule" in n:
        lines.append(f"\n--- {sm.get_name()} ({smc.get_num_materials()} mats) ---")
        for i in range(smc.get_num_materials()):
            mat = smc.get_material(i)
            if not mat: continue
            lines.append(f"  [{i}] {mat.get_path_name()} ({mat.get_class().get_name()})")
            if isinstance(mat, unreal.MaterialInstance):
                par = mat.get_editor_property("parent")
                if par:
                    masters_seen.add(par)
                    lines.append(f"      Parent: {par.get_path_name()}")
                for p in mat.get_editor_property("scalar_parameter_values"):
                    lines.append(f"      Scalar {p.parameter_info.name} = {p.parameter_value}")
                for p in mat.get_editor_property("texture_parameter_values"):
                    lines.append(f"      Tex {p.parameter_info.name} = {p.parameter_value.get_path_name() if p.parameter_value else None}")

lines.append("\n=== MASTER MATERIALS ===")
for m in masters_seen:
    lines.append(f"MASTER: {m.get_path_name()}")
    lines.append(f"  ScalarParams: {mel.get_scalar_parameter_names(m)}")
    lines.append(f"  TextureParams: {mel.get_texture_parameter_names(m)}")
    for prop in ["base_color", "normal", "roughness"]:
        try:
            node = mel.get_material_property_input_node(m, getattr(unreal.MaterialProperty, "MP_" + prop.upper()))
            lines.append(f"  MP_{prop.upper()} <- {node.get_class().get_name() if node else None} ({node.get_name() if node else None})")
        except Exception as e:
            lines.append(f"  MP_{prop.upper()} err: {e}")

out = "\n".join(lines)
with open(r"D:\SektorC\Scripts\ge52_diag_out.txt", "w", encoding="utf-8") as f:
    f.write(out)
print(out)
