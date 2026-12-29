import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-138000.0,-84000.0
for a in eas.get_all_level_actors():
    if a.get_components_by_class(unreal.InstancedStaticMeshComponent): continue
    o,e=a.get_actor_bounds(False)
    dx=max(abs(cx-o.x)-e.x,0); dy=max(abs(cy-o.y)-e.y,0)
    if math.hypot(dx,dy)<15000 and max(e.x,e.y)<20000:
        sms=a.get_components_by_class(unreal.StaticMeshComponent)
        print("A", a.get_actor_label(), a.get_class().get_name(), round(o.x),round(o.y),round(o.z), round(e.x),round(e.y),round(e.z), [c.static_mesh.get_path_name() if c.static_mesh else None for c in sms][:2], a.get_editor_property('hidden'))

