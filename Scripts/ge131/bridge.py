import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        if c.static_mesh and 'Bruecke' in c.static_mesh.get_name():
            for i in range(c.get_instance_count()):
                t=c.get_instance_transform(i, True); L=t.translation
                if -200000<L.x<-150000 and -105000<L.y<-85000:
                    print(a.get_actor_label(), c.static_mesh.get_name(), i, round(L.x), round(L.y), round(L.z), "yaw", round(t.rotation.rotator().yaw), "scale", round(t.scale3d.x,2), round(t.scale3d.y,2), round(t.scale3d.z,2))
