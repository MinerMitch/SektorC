import unreal, traceback
OUT=[]
def P(*a):
    OUT.append(' '.join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        comps = a.get_components_by_class(unreal.StaticMeshComponent)
        hit = False
        for c in comps:
            sm = c.get_editor_property('static_mesh')
            if sm and ('SM_GTA_Tree_Pine' in sm.get_name() or 'Strauch_Alder_Sapling' in sm.get_name()):
                hit = True
        if hit:
            P('ACTOR', a.get_actor_label(), a.get_class().get_name(), 'smcomps', len(comps), 'allcomps', len(a.get_components_by_class(unreal.ActorComponent)), 'loc', a.get_actor_location(), 'scale', a.get_actor_scale3d(), 'hidden', a.is_hidden_ed())
    P('SDS', hasattr(unreal, 'SubobjectDataSubsystem'))
    dn = [a for a in eas.get_all_level_actors() if a.get_actor_label()=='SektorC_DayNightManager'][0]
    P('DN props', [p for p in dir(dn) if not p.startswith('_') and ('time' in p.lower() or 'hour' in p.lower() or 'day' in p.lower())])
    for p in ['time_of_day','current_time','hour','TimeOfDay','CurrentTime']:
        try:
            P('DN', p, dn.get_editor_property(p))
        except Exception as e:
            pass
except Exception:
    P(traceback.format_exc())
open(r'D:\SektorC\Scripts\ge137\pre_swap2.txt','w',encoding='utf-8').write('\n'.join(OUT))
