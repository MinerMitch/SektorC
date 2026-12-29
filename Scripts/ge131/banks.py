import unreal, math
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.StaticMeshComponent):
        if not c.static_mesh or 'Parkbank' not in c.static_mesh.get_name(): continue
        if isinstance(c, unreal.InstancedStaticMeshComponent):
            for i in range(c.get_instance_count()):
                t=c.get_instance_transform(i, True); L=t.translation
                if -172000<L.x<-162000 and -99500<L.y<-93000:
                    print(a.get_actor_label(), c.static_mesh.get_name(), i, round(L.x), round(L.y), round(L.z), round(t.rotation.rotator().yaw), "scale", round(t.scale3d.x,2), round(t.scale3d.z,2))
        else:
            L=a.get_actor_location()
            if -172000<L.x<-162000 and -99500<L.y<-93000: print("SM", a.get_actor_label(), round(L.x), round(L.y), round(L.z))
# component visibility flags of bridge actor
for a in eas.get_all_level_actors():
    if 'Bruecken' in a.get_actor_label():
        c=a.get_component_by_class(unreal.InstancedStaticMeshComponent)
        print(a.get_actor_label(), "hidden_in_game", a.get_editor_property('hidden'), c.is_visible(), c.get_editor_property('hidden_in_game'))
