import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
# objects overlapping a box around road benches
box_c=unreal.Vector(-167800,-96600,4850)
out=unreal.SystemLibrary.box_overlap_actors(w, box_c, unreal.Vector(2500,2000,1500), [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY3, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY4, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY5, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY6], None, [])
acts = out[1] if isinstance(out, tuple) else out
print("overlap", len(acts) if acts else acts)
for a in acts or []:
    print(" ", a.get_actor_label(), a.get_class().get_name())
# all components whose bounds intersect region, including no collision
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.PrimitiveComponent):
        try:
            o,e,r=unreal.SystemLibrary.get_component_bounds(c)
        except Exception: continue
        if abs(o.x+167800) < e.x+2500 and abs(o.y+96600) < e.y+2000 and e.z < 600:
            mn = c.static_mesh.get_name() if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh else c.get_class().get_name()
            print("B", a.get_actor_label(), c.get_name(), mn, round(o.x), round(o.y), round(o.z), round(e.x), round(e.y), round(e.z), c.get_collision_enabled(), c.is_visible())
