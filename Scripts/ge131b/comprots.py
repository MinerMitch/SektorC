import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37'):
        print('==', a.get_actor_label(), a.get_actor_rotation(), a.get_actor_transform().scale3d)
        for c in a.get_components_by_class(unreal.SceneComponent):
            rr=c.get_world_rotation()
            print('  ', c.get_name(), c.get_class().get_name(), [round(rr.pitch,1), round(rr.yaw,1), round(rr.roll,1)], c.get_world_scale())
