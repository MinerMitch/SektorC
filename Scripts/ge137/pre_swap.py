import unreal, traceback
OUT=[]
def P(*a):
    OUT.append(' '.join(str(x) for x in a))
try:
    base = '/Game/SektorC/FabFoliage_GE137/'
    for n in ['Forest_03','Forest_04','Sapling_02','Sapling_03']:
        sm = unreal.load_asset(base + 'SM_GE137_CommonHazel_' + n)
        agg = sm.get_editor_property('body_setup').get_editor_property('agg_geom')
        P('HAZEL', n, 'simple', [len(list(agg.get_editor_property(k))) for k in ['sphyl_elems','convex_elems','box_elems','sphere_elems']], str(sm.get_editor_property('body_setup').get_editor_property('collision_trace_flag')), [m.material_interface.get_name() if m.material_interface else None for m in sm.static_materials])
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        cn = a.get_class().get_name()
        lab = a.get_actor_label()
        if any(k in cn for k in ['Sky','Weather','Day','Sun','Ultra']) or any(k in lab for k in ['Sky','Wetter','Weather','Day','Sonne']):
            P('ENV', lab, cn)
    a0 = None
    for a in eas.get_all_level_actors():
        if a.get_actor_label() == 'HISM_Sachsenring_Pine':
            a0 = a
    P('pine actor class', a0.get_class().get_name(), [m for m in dir(a0) if 'component' in m.lower()])
    P('add fn', [m for m in dir(unreal) if 'AddComponent' in m or 'ComponentUtil' in m])
except Exception:
    P(traceback.format_exc())
open(r'D:\SektorC\Scripts\ge137\pre_swap.txt','w',encoding='utf-8').write('\n'.join(OUT))
