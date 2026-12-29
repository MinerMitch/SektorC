import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-123300.0,-83000.0
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True); l=t.translation
            if math.hypot(l.x-cx,l.y-cy)<4000:
                m=c.static_mesh
                print("I", a.get_actor_label(), i, m.get_name() if m else None, round(l.x), round(l.y), round(l.z), round(t.rotation.rotator().yaw,1), round(t.rotation.rotator().pitch,1), round(t.rotation.rotator().roll,1), t.scale3d)
    if a.get_components_by_class(unreal.InstancedStaticMeshComponent): continue
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        o,e=a.get_actor_bounds(False)
        if math.hypot(max(abs(cx-o.x)-e.x,0), max(abs(cy-o.y)-e.y,0))<3000 and max(e.x,e.y)<30000:
            print("A", a.get_actor_label(), a.get_class().get_name(), c.get_class().get_name(), round(o.x),round(o.y),round(o.z))
            break

