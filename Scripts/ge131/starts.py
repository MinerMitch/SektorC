import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    cn=a.get_class().get_name()
    if 'PlayerStart' in cn or a.get_actor_label() in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37'):
        print(a.get_actor_label(), cn, a.get_actor_location(), a.get_actor_rotation())
