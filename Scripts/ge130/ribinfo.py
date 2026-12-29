import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lb=a.get_actor_label()
    if any(k in lb for k in ["Ribbon","CRO_","Strassen","Bordstein","Gelaende","Flicken","Markier","Wittgen","Leipzig"]):
        o,e=a.get_actor_bounds(False)
        print(lb, a.get_class().get_name(), "c", round(o.x), round(o.y), round(o.z), "ext", round(e.x), round(e.y), round(e.z))
