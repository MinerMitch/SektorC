import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
# trace down at bench positions estimated: around road near -167000,-96500
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    cls=a.get_class().get_name()
    comps=a.get_components_by_class(unreal.PrimitiveComponent)
    for c in comps:
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                L=c.get_instance_transform(i, True).translation
                if -169500<L.x<-165500 and -97500<L.y<-95000:
                    print("ISM", lb, c.static_mesh.get_name() if c.static_mesh else None, i, round(L.x), round(L.y), round(L.z))
        else:
            L=c.get_world_location()
            if -169500<L.x<-165500 and -97500<L.y<-95000:
                mn = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else c.get_class().get_name()
                print("C", lb, cls, c.get_name(), mn, round(L.x), round(L.y), round(L.z))
    if not comps:
        L=a.get_actor_location()
        if -169500<L.x<-165500 and -97500<L.y<-95000:
            print("A", lb, cls, round(L.x), round(L.y), round(L.z))
