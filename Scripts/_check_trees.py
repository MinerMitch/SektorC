import unreal
sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actors = sub.get_all_level_actors()
for a in actors:
    comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
    if comps:
        for c in comps:
            m = c.static_mesh
            mpath = m.get_path_name() if m else 'None'
            cnt = c.get_instance_count()
            if cnt > 0:
                print(f'{a.get_actor_label()} | {c.get_name()} | count={cnt} | vis={c.is_visible()} | mesh={mpath}')
