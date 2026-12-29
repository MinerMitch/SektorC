import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_name() in ('Actor_102',) or a.get_actor_label().startswith('HISM_NWO_Reused') or 'Dach' in a.get_actor_label() or 'Roof' in a.get_actor_label():
        o,e=a.get_actor_bounds(False)
        comps=a.get_components_by_class(unreal.StaticMeshComponent)
        print(a.get_name(), a.get_actor_label(), a.get_class().get_name(), [ (c.get_name(), c.static_mesh.get_path_name() if c.static_mesh else None, c.get_collision_enabled(), c.is_visible()) for c in comps], [round(o.x),round(o.y),round(o.z)], a.get_editor_property('hidden'))
# components whose bounds include point near fin? list all actors with static mesh not instanced, bounds near -144800,-89700
for a in eas.get_all_level_actors():
    o,e=a.get_actor_bounds(False)
    if abs(o.x+144800)<e.x+500 and abs(o.y+89700)<e.y+500 and e.z>300 and not a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        print('B', a.get_name(), a.get_actor_label(), a.get_class().get_name(), [round(o.x),round(o.y),round(o.z)], [round(e.x),round(e.y),round(e.z)])

