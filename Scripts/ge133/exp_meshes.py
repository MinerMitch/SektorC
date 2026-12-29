import unreal, os
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
out = "C:/Users/heini/ge133_stage/meshes"
os.makedirs(out, exist_ok=True)
seen = set()
for a in eas.get_all_level_actors():
    if a.is_hidden_ed() or a.get_editor_property("hidden"): continue
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    for c in comps:
        if isinstance(c, unreal.InstancedStaticMeshComponent): continue
        sm = c.static_mesh
        if not sm: continue
        p = sm.get_path_name().split(".")[0]
        if p in seen: continue
        seen.add(p)
        if not c.is_visible(): continue
        name = p.split("/")[-1]
        t = unreal.AssetExportTask()
        t.object = sm
        t.filename = out + "/" + name + ".obj"
        t.automated = True
        t.replace_identical = True
        t.prompt = False
        ok = unreal.Exporter.run_asset_export_task(t)
        print(ok, a.get_actor_label(), p, c.get_class().get_name())
