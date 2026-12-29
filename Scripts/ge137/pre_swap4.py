import unreal, traceback
OUT=[]
def P(*a):
    OUT.append(' '.join(str(x) for x in a))
try:
    c = None
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        if a.get_actor_label()=='HISM_Sachsenring_Pine':
            c = a.get_components_by_class(unreal.HierarchicalInstancedStaticMeshComponent)[0]
    P([m for m in dir(c) if 'override' in m.lower() or 'material' in m.lower()])
    P('dup', hasattr(eas, 'duplicate_actor'))
    for a in eas.get_all_level_actors():
        cn = a.get_class().get_name()
        if 'PlayerStart' in cn or 'DayNight' in cn:
            P('PS', a.get_actor_label(), cn, a.get_actor_location())
    dn = [a for a in eas.get_all_level_actors() if a.get_actor_label()=='SektorC_DayNightManager'][0]
    P('DN', [p for p in dir(dn) if not p.startswith('_') and p[0].islower()][:150])
except Exception:
    P(traceback.format_exc())
open(r'D:\SektorC\Scripts\ge137\pre_swap4.txt','w',encoding='utf-8').write('\n'.join(OUT))
