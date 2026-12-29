import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
print("IN_PIE", les.is_in_play_in_editor())
cx, cy = 27858.0, -3227.0
for a in eas.get_all_level_actors():
    loc = a.get_actor_location()
    d = ((loc.x-cx)**2 + (loc.y-cy)**2) ** 0.5
    label = a.get_actor_label()
    cls = a.get_class().get_name()
    comps = []
    try:
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.get_editor_property('static_mesh')
            comps.append((c.get_name(), m.get_name() if m else None, c.get_instance_count()))
    except Exception as e:
        comps.append(str(e))
    if d < 12000 or comps or 'Wasser' in label or 'Landscape' in cls or 'Terrain' in label or 'Karte' in label:
        rot = a.get_actor_rotation()
        print(round(d), label, cls, a.get_name(), round(loc.x), round(loc.y), round(loc.z), "rpy", round(rot.roll,2), round(rot.pitch,2), round(rot.yaw,2), comps)
