import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy,cz=-185276.0,-98056.0,5238.0
out=[]
for a in eas.get_all_level_actors():
    o,e=a.get_actor_bounds(False)
    # distance from center to bounds box
    dx=max(abs(cx-o.x)-e.x,0); dy=max(abs(cy-o.y)-e.y,0)
    d=math.hypot(dx,dy)
    if d<9000:
        sms=[c for c in a.get_components_by_class(unreal.StaticMeshComponent)]
        meshes=sorted(set((c.static_mesh.get_name() if c.static_mesh else 'None') for c in sms))
        ninst=sum(c.get_instance_count() if hasattr(c,'get_instance_count') else 0 for c in sms)
        out.append((round(d), a.get_actor_label(), a.get_class().get_name(), round(o.x),round(o.y),round(o.z), round(e.x),round(e.y),round(e.z), meshes[:4], ninst, a.get_editor_property('hidden')))
for t in sorted(out): print(t)

