import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sorted(eas.get_all_level_actors(), key=lambda x: x.get_actor_label()):
    if not isinstance(a, unreal.StaticMeshActor): continue
    lbl = a.get_actor_label()
    low = lbl.lower()
    if any(k in low for k in ("ampel", "ge114_", "schild", "sign", "lamp", "laterne", "busstop", "crosswalk", "tree", "bush", "house", "haus", "bldg", "gebaeude", "parked", "car", "guardrail", "overpass", "gantry", "bruecke_ueberfuehrung", "fence", "wall", "mauer")):
        continue
    if any(k in low for k in ("b95", "ge116", "ge117", "ge118", "ge126", "ge129", "ge130", "ge131", "kreuz", "a4_", "a72_ext_road", "leipziger", "cro_")):
        smc = a.static_mesh_component
        sm = smc.static_mesh.get_name() if (smc and smc.static_mesh) else ""
        mats = [smc.get_material(i).get_name() if smc.get_material(i) else "None" for i in range(smc.get_num_materials())]
        org, ext = a.get_actor_bounds(False)
        print(f"{lbl:52s} | H={int(a.is_hidden_ed())} | x=[{org.x-ext.x:8.0f}..{org.x+ext.x:8.0f}] y=[{org.y-ext.y:8.0f}..{org.y+ext.y:8.0f}] | {sm} | {mats}")
