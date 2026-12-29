
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows=[]
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        m=c.static_mesh.get_name() if c.static_mesh else "?"
        n=c.get_instance_count()
        mats=[c.get_material(i).get_name() if c.get_material(i) else None for i in range(min(c.get_num_materials(),3))]
        o,e=a.get_actor_bounds(False)
        rows.append((lb, c.get_name(), m, n, str(c.get_collision_enabled()), mats, round(o.x), round(o.y), round(e.x), round(e.y), c.is_visible()))
for r in rows:
    s=" ".join(map(str,r)).lower()
    if any(k in s for k in ["gras","grass","wiese","busch","bush","flicken","patch","kraut","flower","blum"]):
        print(r)
print("total ism comps", len(rows))
