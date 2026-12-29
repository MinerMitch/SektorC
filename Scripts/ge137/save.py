import unreal, traceback
OUT=[]
def P(*a):
    OUT.append(' '.join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    shown = 0
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property('static_mesh')
            if sm and 'NorwaySpruce' in sm.get_name() and isinstance(c, unreal.InstancedStaticMeshComponent) and shown < 6 and c.get_instance_count():
                t = c.get_instance_transform(0, True)
                P('SCALE', a.get_actor_label(), sm.get_name(), round(t.scale3d.x,3), round(t.scale3d.z,3), 'coll', c.get_collision_enabled(), 'mats', [m.get_name() if m else None for m in c.get_materials()])
                shown += 1
            if sm and 'CommonHazel' in sm.get_name() and shown < 10:
                P('SHRUB', a.get_actor_label(), sm.get_name(), 'coll', c.get_collision_enabled(), 'mats', [m.get_name() if m else None for m in c.get_materials()])
                shown += 1
    P('DIRTY_MAPS_BEFORE', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
    P('DIRTY_CONTENT_BEFORE', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    P('SAVE', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True))
    P('DIRTY_MAPS', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])
    P('DIRTY_CONTENT', [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
except Exception:
    P(traceback.format_exc())
open(r'D:\SektorC\Scripts\ge137\save.txt','w',encoding='utf-8').write('\n'.join(OUT))
