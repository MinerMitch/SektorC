
import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w = ues.get_editor_world() or ues.get_game_world()
print("WORLD:", w.get_name() if w else None, "IS_PIE:", ues.get_editor_world() is None)
actors = unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor)
keywords = ("laterne", "lampe", "licht", "mast", "lamp", "streetlight", "leuchte")
tree_actors = []
lantern_actors = []
lantern_by_sm = {}
for a in actors:
    lbl = a.get_actor_label()
    folder = str(a.get_folder_path())
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        sm = c.static_mesh
        if not sm: continue
        sm_name = sm.get_name()
        sm_path = sm.get_path_name()
        is_tree = "/Foliage/Sommer/" in sm_path or sm_name.startswith("SM_Baum_") or sm_name.startswith("SM_Gebuesch_")
        is_lantern = any(k in sm_name.lower() for k in keywords) or any(k in lbl.lower() for k in keywords)
        if not (is_tree or is_lantern): continue
        prof = str(c.get_collision_profile_name())
        en = str(c.get_collision_enabled())
        entry = {
            "actor": lbl, "folder": folder, "comp": c.get_name(),
            "class": c.get_class().get_name(), "sm": sm_name,
            "profile": prof, "enabled": en
        }
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            cnt = c.get_instance_count()
            entry["instances"] = cnt
            if cnt > 0:
                sxs, szs = [], []
                step = max(1, cnt // 200)
                for i in range(0, cnt, step):
                    t = c.get_instance_transform(i, world_space=True)
                    sxs.append(t.scale3d.x); szs.append(t.scale3d.z)
                entry["scale_xy"] = [round(min(sxs),2), round(sum(sxs)/len(sxs),2), round(max(sxs),2)]
                entry["scale_z"] = [round(min(szs),2), round(sum(szs)/len(szs),2), round(max(szs),2)]
        else:
            sc = a.get_actor_scale3d()
            entry["scale"] = [round(sc.x,2), round(sc.y,2), round(sc.z,2)]
        if is_tree:
            tree_actors.append(entry)
        if is_lantern:
            lantern_actors.append(entry)
            lantern_by_sm[sm_name] = lantern_by_sm.get(sm_name, 0) + (entry.get("instances", 1))

print("PIE_JSON_START")
print(json.dumps({
    "total_actors": len(actors),
    "tree_actors": tree_actors,
    "lantern_by_sm": lantern_by_sm,
    "lantern_actors_sample": lantern_actors[:25],
    "lantern_actors_total": len(lantern_actors),
}, indent=2))
print("PIE_JSON_END")
