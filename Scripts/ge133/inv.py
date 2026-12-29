import unreal, json
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()
print("WORLD:", w.get_name(), "IN_PIE:", les.is_in_play_in_editor())
out = []
for a in eas.get_all_level_actors():
    lbl = a.get_actor_label()
    cls = a.get_class().get_name()
    comps = a.get_components_by_class(unreal.StaticMeshComponent)
    meshes = []
    for c in comps:
        sm = c.static_mesh
        if sm: meshes.append(sm.get_path_name())
    o, e = a.get_actor_bounds(False)
    hid = a.is_hidden_ed() or a.get_editor_property("hidden")
    out.append(dict(lbl=lbl, cls=cls, meshes=meshes, loc=[a.get_actor_location().x, a.get_actor_location().y, a.get_actor_location().z],
        rot=a.get_actor_rotation().yaw, scale=[a.get_actor_scale3d().x,a.get_actor_scale3d().y,a.get_actor_scale3d().z],
        b=[o.x,o.y,o.z,e.x,e.y,e.z], hidden=bool(hid), folder=str(a.get_folder_path())))
json.dump(out, open("C:/Users/heini/ge133_stage/actors.json","w"))
print("ACTORS", len(out))
