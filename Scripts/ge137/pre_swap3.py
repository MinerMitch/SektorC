import unreal, traceback
OUT=[]
def P(*a):
    OUT.append(' '.join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property('static_mesh')
            if sm and ('SM_GTA_Tree_Pine' in sm.get_name() or 'Strauch_Alder_Sapling' in sm.get_name()):
                info = []
                for p in ['num_custom_data_floats','instance_start_cull_distance','instance_end_cull_distance','cast_shadow','mobility','hidden_in_game','visible','affect_distance_field_lighting']:
                    try:
                        info.append((p, str(c.get_editor_property(p))))
                    except Exception as e:
                        info.append((p, 'na'))
                P('COMP', a.get_actor_label(), a.tags, a.get_editor_property('hidden'), info)
    dn = [a for a in eas.get_all_level_actors() if a.get_actor_label()=='SektorC_DayNightManager'][0]
    P('DN', [p for p in dir(dn) if not p.startswith('_')][:200])
except Exception:
    P(traceback.format_exc())
open(r'D:\SektorC\Scripts\ge137\pre_swap3.txt','w',encoding='utf-8').write('\n'.join(OUT))
