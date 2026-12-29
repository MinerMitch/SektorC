import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
cx,cy=-76429,-36192
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if isinstance(c, unreal.InstancedStaticMeshComponent): continue
        m=c.static_mesh
        if not m: continue
        o,e,r=unreal.SystemLibrary.get_component_bounds(c)
        if abs(o.x-cx) < e.x+500 and abs(o.y-cy) < e.y+500 and e.z < 3000:
            mats=[c.get_material(i).get_name() if c.get_material(i) else None for i in range(c.get_num_materials())]
            print(a.get_actor_label(), a.get_class().get_name(), m.get_name(), mats[:5], 'coll', c.get_collision_enabled(), 'vis', c.is_visible(), 'hid', a.get_editor_property('hidden'), 'z', round(o.z), 'ez', round(e.z))
