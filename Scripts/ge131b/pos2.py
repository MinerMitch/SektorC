import unreal
exec(open("D:/SektorC/Scripts/ge131/edpos131.py").read())
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if 'Salzstrasse37' in lab or lab in ('GE127_TrafficVeh_07','GE127_TrafficVeh_03'):
        o,e=a.get_actor_bounds(False)
        print(lab, a.get_name(), a.get_actor_location(), a.get_actor_rotation(), 'origin', o, 'ext', e)

