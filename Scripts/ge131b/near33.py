import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
cx,cy=-142297.0,-83670.0
for a in eas.get_all_level_actors():
    o,e=a.get_actor_bounds(False)
    dx=max(abs(cx-o.x)-e.x,0); dy=max(abs(cy-o.y)-e.y,0)
    if math.hypot(dx,dy)<12000 and max(e.x,e.y)<15000:
        sms=a.get_components_by_class(unreal.StaticMeshComponent)
        print("A", a.get_actor_label(), a.get_class().get_name(), round(o.x),round(o.y),round(o.z), round(e.x),round(e.y),round(e.z), [c.static_mesh.get_name() if c.static_mesh else None for c in sms][:2], a.get_editor_property('hidden'))
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for i in range(c.get_instance_count()):
            t=c.get_instance_transform(i, True); l=t.translation
            if math.hypot(l.x-cx,l.y-cy)<9000:
                m=c.static_mesh
                print("I", a.get_actor_label(), i, m.get_name() if m else None, round(l.x), round(l.y), round(l.z), round(t.rotation.rotator().yaw,1))

