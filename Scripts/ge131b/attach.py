import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
boxes={'471':(-186015,-97536,-184733,-95808),'498':(-184560,-99424,-183705,-98519),'block':(-182594,-99489,-180294,-94728),'west':(-77549,-35239,-74846,-32667)}
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True); l=t.translation
            for k,(x0,y0,x1,y1) in boxes.items():
                if x0-300<l.x<x1+300 and y0-300<l.y<y1+300:
                    m=c.static_mesh
                    print(k, a.get_actor_label(), c.get_name(), i, m.get_name() if m else None, round(l.x), round(l.y), round(l.z))
    if not a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        l=a.get_actor_location()
        for k,(x0,y0,x1,y1) in boxes.items():
            if x0-300<l.x<x1+300 and y0-300<l.y<y1+300:
                print(k,'ACTOR',a.get_actor_label(),a.get_class().get_name(),round(l.x),round(l.y),round(l.z))

