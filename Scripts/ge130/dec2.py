import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    ds=a.get_components_by_class(unreal.DecalComponent)
    if ds:
        for d in ds:
            l=d.get_world_location()
            m=d.decal_material
            if -210000<l.x<-55000 and -110000<l.y<-18000:
                print("DECAL", a.get_actor_label(), d.get_name(), m.get_path_name() if m else None, [round(l.x),round(l.y),round(l.z)], d.is_visible())
    if a.get_class().get_name().find("Decal")>=0:
        print("DECALACTOR", a.get_actor_label(), a.get_actor_location())
# ribbon components
for a in eas.get_all_level_actors():
    if a.get_actor_label()=="GE118_LeipzigerStr_Asphalt_Ribbon":
        for c in a.get_components_by_class(unreal.ActorComponent):
            print("RIBCOMP", c.get_name(), c.get_class().get_name())
        c=a.get_component_by_class(unreal.StaticMeshComponent)
        print("overlay", c.get_editor_property("overlay_material"))
        for i in range(c.get_num_materials()):
            m=c.get_material(i)
            print("mat", i, m.get_path_name() if m else None, m.get_class().get_name() if m else None)
