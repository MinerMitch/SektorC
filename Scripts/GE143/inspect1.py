import unreal, json
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
w = ues.get_editor_world()
print("WORLD", w.get_name())
acts = eas.get_all_level_actors()
print("NACTORS", len(acts))
cx, cy = 27858.0, -3227.0
out = []
for a in acts:
    loc = a.get_actor_location()
    d = ((loc.x-cx)**2 + (loc.y-cy)**2) ** 0.5
    label = a.get_actor_label()
    cls = a.get_class().get_name()
    if d < 9000 or 'Wasser' in label or 'Water' in label or 'Fluss' in label or 'Bruecke' in label or 'Bridge' in label or 'Brücke' in label:
        rot = a.get_actor_rotation()
        sc = a.get_actor_scale3d()
        mesh = ""
        try:
            comps = a.get_components_by_class(unreal.StaticMeshComponent)
            for c in comps:
                m = c.get_editor_property('static_mesh')
                if m:
                    mesh += m.get_path_name() + " mats=" + ",".join([ (c.get_material(i).get_name() if c.get_material(i) else "None") for i in range(c.get_num_materials())]) + "; "
        except Exception as e:
            mesh = "err " + str(e)
        out.append((round(d), label, cls, round(loc.x), round(loc.y), round(loc.z), round(rot.roll,2), round(rot.pitch,2), round(rot.yaw,2), round(sc.x,3), round(sc.y,3), round(sc.z,3), mesh[:300]))
out.sort(key=lambda t: t[0])
for o in out:
    print(o)
