
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c=(-273607,-217357,3664)
for a in eas.get_all_level_actors():
    for comp in a.get_components_by_class(unreal.PrimitiveComponent):
        if isinstance(comp, unreal.InstancedStaticMeshComponent):
            for i in range(comp.get_instance_count()):
                p=comp.get_instance_transform(i, True).translation
                d=math.hypot(p.x-c[0], p.y-c[1])
                if d<4000: print("INST", a.get_actor_label(), comp.static_mesh.get_name() if comp.static_mesh else None, i, round(d), round(p.z))
        else:
            try:
                o,e,_=unreal.SystemLibrary.get_component_bounds(comp)
            except Exception as ex:
                continue
            dx=max(abs(c[0]-o.x)-e.x,0); dy=max(abs(c[1]-o.y)-e.y,0)
            if math.hypot(dx,dy)<2500 and max(e.x,e.y)<60000:
                print(a.get_actor_label(), comp.get_name(), comp.get_class().get_name(), [round(o.x),round(o.y),round(o.z)], [round(e.x),round(e.y),round(e.z)], comp.is_visible())
