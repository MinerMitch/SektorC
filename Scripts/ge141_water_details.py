import unreal, json

eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    if any(k in lbl.lower() for k in ['wasser', 'water', 'teich', 'fluss', 'river', 'lake', 'pond', 'bach']):
        if 'schild' in lbl.lower() or 'gelaender' in lbl.lower() or 'infotafel' in lbl.lower() or 'promenade' in lbl.lower():
            continue
        smc = a.get_component_by_class(unreal.StaticMeshComponent)
        info = {"label": lbl, "name": a.get_name(), "class": a.get_class().get_name()}
        if smc and smc.static_mesh:
            sm = smc.static_mesh
            info["mesh"] = sm.get_path_name()
            slots = []
            for idx, smat in enumerate(sm.static_materials):
                mat_comp = smc.get_material(idx)
                slots.append({
                    "idx": idx,
                    "slot_name": str(smat.material_slot_name),
                    "mesh_mat": smat.material_interface.get_path_name() if smat.material_interface else None,
                    "actor_mat": mat_comp.get_path_name() if mat_comp else None
                })
            info["slots"] = slots
            info["collision"] = str(smc.get_collision_profile_name())
            info["collision_enabled"] = str(smc.get_collision_enabled())
        print(json.dumps(info, ensure_ascii=False))
