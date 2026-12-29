import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() == 'SC_Landscape_Schlossberg':
        m = a.get_editor_property('landscape_material')
        base = m.get_base_material() if m else None
        print(f"LANDSCAPE_MAT={m.get_path_name() if m else None} two_sided={base.get_editor_property('two_sided') if base else None}")
