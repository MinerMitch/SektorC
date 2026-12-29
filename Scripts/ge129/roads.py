import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lb = a.get_actor_label()
    if any(k in lb.lower() for k in ["strasse", "stra�e", "road", "autobahn", "a72", "a4", "b95", "bruecke", "br�cke", "ring", "fahrbahn", "route", "highway"]):
        o, e = a.get_actor_bounds(False)
        meshes = []
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            if c.static_mesh: meshes.append(c.static_mesh.get_name())
        print(lb, "|", a.get_class().get_name(), "| org", round(o.x), round(o.y), round(o.z), "| ext", round(e.x), round(e.y), round(e.z), "|", meshes[:2], "| hid", a.get_editor_property("hidden"), "|", a.get_folder_path())
