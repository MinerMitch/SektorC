import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ('BP_Auto_Salzstrasse37','BP_SektorC_Offroad_Salzstrasse37'):
        print('==',a.get_actor_label(), a.get_class().get_name())
        for c in a.get_components_by_class(unreal.SceneComponent):
            try:
                o,e,r=unreal.SystemLibrary.get_component_bounds(c)
                print('  ',c.get_name(), c.get_class().get_name(), 'ext',(round(e.x),round(e.y),round(e.z)), 'vis', c.is_visible())
            except Exception as ex: print('  ',c.get_name(), ex)
        mesh=a.get_component_by_class(unreal.SkeletalMeshComponent)
        if mesh:
            print('  mesh loc', mesh.get_world_location(), 'rel', mesh.get_editor_property('relative_location'))
            print('  sim', mesh.is_simulating_physics())
