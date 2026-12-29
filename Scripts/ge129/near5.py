
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c=(-274600,-218300)
for a in eas.get_all_level_actors():
    for comp in a.get_components_by_class(unreal.StaticMeshComponent):
        if isinstance(comp, unreal.InstancedStaticMeshComponent):
            for i in range(comp.get_instance_count()):
                p=comp.get_instance_transform(i, True).translation
                if math.hypot(p.x-c[0], p.y-c[1])<6000:
                    print("INST", a.get_actor_label(), i, round(p.x), round(p.y), round(p.z))
            continue
        o,e,_=unreal.SystemLibrary.get_component_bounds(comp)
        dx=max(abs(c[0]-o.x)-e.x,0); dy=max(abs(c[1]-o.y)-e.y,0)
        if math.hypot(dx,dy)<3000:
            print(a.get_actor_label(), comp.static_mesh.get_name() if comp.static_mesh else None, [round(v) for v in (o.x,o.y,o.z)], [round(v) for v in (e.x,e.y,e.z)], comp.is_visible())
