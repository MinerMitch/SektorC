import unreal
OUT = []
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    P("IN_PIE", les.is_in_play_in_editor())
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    P("WORLD", w.get_path_name())
    P("DIRTY_CONTENT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()), "DIRTY_MAPS", len(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()))
    from collections import Counter
    cnt = Counter()
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    P("ACTORS", len(actors))
    for a in actors:
        for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
            m = c.static_mesh
            name = m.get_path_name() if m else "None"
            n = c.get_instance_count()
            cnt[(a.get_actor_label(), c.get_name(), name)] += n
    for k, v in sorted(cnt.items(), key=lambda x: -x[1]):
        s = " | ".join(k)
        if any(t in s.lower() for t in ["baum","tree","nadel","fichte","kiefer","pine","spruce","strauch","bush","shrub","alder","hornbeam","foliage","hecke","gebuesch"]):
            P(v, s)
except Exception as e:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\inv.txt","w",encoding="utf-8").write("\n".join(OUT))
