import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    l=a.get_actor_location()
    lab=a.get_actor_label()
    if -15000<l.x<-8000 and -6000<l.y<500 and not lab.startswith('SM_Salz_GE111_Hedge'):
        print(lab, a.get_class().get_name(), round(l.x), round(l.y), round(l.z), round(a.get_actor_rotation().yaw,1))
