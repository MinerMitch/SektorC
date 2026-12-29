import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if lab in ('SM_Gebaeude_NordWest','SM_Gebaeude_West'):
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        m=c.static_mesh
        bs=m.get_editor_property('body_setup')
        print(lab, 'collision', c.get_collision_enabled(), c.get_collision_profile_name(), 'flag', bs.get_editor_property('collision_trace_flag') if bs else None, 'lods', m.get_num_lods(), 'nanite', m.get_editor_property('nanite_settings').get_editor_property('enabled'))
        print('  actor loc', a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d())
# gray roof: list actors near intersection. find wittgensdorfer crossing by searching labels
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if 'wittgen' in lab.lower() or 'Wittgen' in lab: print('W', lab, a.get_actor_location())
print('cam', ues.get_level_viewport_camera_info())

