
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label()=="HISM_NWO_Infotafel":
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            print(c.get_name(), c.static_mesh.get_path_name(), c.get_instance_count(), a.get_actor_transform())
            t=c.get_instance_transform(39, True)
            print(t)
            b=c.static_mesh.get_bounds()
            print(b.origin, b.box_extent)
            for j in range(c.get_num_materials()):
                m=c.get_material(j); print(j, m.get_name() if m else None)
            # neighbors
            for i in range(c.get_instance_count()):
                p=c.get_instance_transform(i, True).translation
                if (p.x+79485)**2+(p.y+38354)**2 < 6000**2:
                    print(i, round(p.x), round(p.y), round(p.z), c.get_instance_transform(i, True).rotation.rotator())
