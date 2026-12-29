import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    if 'Ribbon' in lb or 'Leipziger' in lb or isinstance(a, unreal.DecalActor):
        comps=a.get_components_by_class(unreal.PrimitiveComponent)
        info=[]
        for c in comps:
            mats=[]
            for i in range(c.get_num_materials()):
                mm=c.get_material(i); mats.append(mm.get_name() if mm else None)
            mesh = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else c.get_class().get_name()
            info.append((mesh, mats, c.is_visible()))
        print(lb, a.get_class().get_name(), info, 'hidden', a.get_editor_property('hidden'))
