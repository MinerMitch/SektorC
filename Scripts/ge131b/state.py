import unreal
ues=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les=unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w=ues.get_editor_world()
print('world', w.get_name(), 'pie', les.is_in_play_in_editor())
print('dirty maps', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
print('dirty content', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ('SM_Gebaeude_NordWest','SM_Gebaeude_West'):
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            print(a.get_actor_label(), c.static_mesh.get_path_name())
print(unreal.EditorAssetLibrary.list_assets('/Game/SektorC/M1TestfahrtFix_GE131', recursive=True))

