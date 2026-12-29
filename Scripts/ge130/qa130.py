import unreal
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
w=ues.get_editor_world()
nm=0; tot=0; names=[]
for a in eas.get_all_level_actors():
    for c in a.get_components_by_class(unreal.LightComponent):
        tot+=1
        if c.get_editor_property('mobility')!=unreal.ComponentMobility.MOVABLE:
            nm+=1; names.append(a.get_actor_label())
print('lights', tot, 'non_movable_lights', nm, names[:10])
unreal.SystemLibrary.execute_console_command(w, 'rhi.DumpMemory')
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
print('in_pie', les.is_in_play_in_editor())
print('dirty', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()], [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
