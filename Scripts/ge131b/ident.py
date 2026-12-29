import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
for a in eas.get_all_level_actors():
    if a.get_name() in ('StaticMeshActor_20','StaticMeshActor_25','StaticMeshActor_974','StaticMeshActor_55','Actor_55'):
        o,e=a.get_actor_bounds(False)
        sms=a.get_components_by_class(unreal.StaticMeshComponent)
        info=[]
        for c in sms:
            m=c.static_mesh
            info.append((c.get_name(), m.get_path_name() if m else None, [ (c.get_material(i).get_path_name() if c.get_material(i) else None) for i in range(c.get_num_materials())], c.get_collision_enabled(), c.is_visible()))
        print(a.get_name(), a.get_actor_label(), a.get_class().get_name(), a.get_actor_location(), a.get_actor_rotation(), a.get_actor_scale3d(), 'bounds', o, e, info, 'hidden', a.get_editor_property('hidden'), a.is_hidden_ed(), 'folder', a.get_folder_path())

