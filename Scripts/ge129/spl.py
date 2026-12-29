
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
c=(-273607,-217357)
for a in eas.get_all_level_actors():
    for comp in a.get_components_by_class(unreal.PrimitiveComponent):
        cn=comp.get_class().get_name()
        if isinstance(comp, unreal.InstancedStaticMeshComponent): continue
        if "Spline" in cn or "Cable" in cn or "Line" in cn or "Decal" in cn:
            o,e,_=unreal.SystemLibrary.get_component_bounds(comp)
            dx=max(abs(c[0]-o.x)-e.x,0); dy=max(abs(c[1]-o.y)-e.y,0)
            if math.hypot(dx,dy)<20000:
                print(a.get_actor_label(), comp.get_name(), cn, [round(v) for v in (o.x,o.y,o.z)], [round(v) for v in (e.x,e.y,e.z)])
