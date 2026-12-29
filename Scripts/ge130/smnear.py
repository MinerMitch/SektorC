import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if isinstance(c, unreal.InstancedStaticMeshComponent): continue
        o,e=a.get_actor_bounds(False)
        if o.x+e.x < -210000 or o.x-e.x > -55000 or o.y+e.y < -110000 or o.y-e.y > -18000: continue
        if max(e.x,e.y) > 30000: continue
        m=c.static_mesh
        mats=[c.get_material(i).get_name() if c.get_material(i) else None for i in range(min(c.get_num_materials(),3))]
        print("SM", lb, a.get_class().get_name(), c.get_name(), m.get_name() if m else None, [round(o.x),round(o.y),round(o.z)], [round(e.x),round(e.y),round(e.z)], c.is_visible(), mats)

