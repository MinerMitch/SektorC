import unreal, collections
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    pine = 0
    shrubs = collections.Counter()
    samples = 0
    for a in eas.get_all_level_actors():
        comps = a.get_components_by_class(unreal.InstancedStaticMeshComponent)
        for c in comps:
            sm = c.get_editor_property("static_mesh")
            if not sm: continue
            path = sm.get_path_name()
            n = c.get_instance_count()
            if "SM_GTA_Tree_Pine" in path:
                pine += n
                if samples < 3 and n:
                    t = c.get_instance_transform(0, True)
                    P("PINE", a.get_actor_label(), c.get_name(), n, "scale", t.scale3d, "coll", c.get_collision_enabled(), "profile", c.get_collision_profile_name())
                    samples += 1
            if "Strauch_Alder_Sapling" in path:
                shrubs[path.split("/")[-1]] += n
        # static mesh actors
        if isinstance(a, unreal.StaticMeshActor):
            smc = a.static_mesh_component
            sm = smc.static_mesh if smc else None
            if sm and ("SM_GTA_Tree_Pine" in sm.get_path_name() or "Strauch_Alder_Sapling" in sm.get_path_name()):
                P("SMA", a.get_actor_label(), sm.get_name(), a.get_actor_scale3d())
    P("PINE TOTAL", pine)
    P("SHRUBS", dict(shrubs))
    # foliage actors
    for a in eas.get_all_level_actors():
        if "Foliage" in a.get_class().get_name() or "InstancedFoliage" in a.get_class().get_name():
            P("FOLIAGE ACTOR", a.get_actor_label(), a.get_class().get_name())
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\counts.txt","w",encoding="utf-8").write("\n".join(OUT))
