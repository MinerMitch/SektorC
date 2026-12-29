import unreal, collections
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    rows = collections.defaultdict(lambda: [0,0])
    scales = collections.defaultdict(list)
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm: continue
            nm = sm.get_name()
            if "SM_GTA_Tree_Pine" in nm or "Strauch_Alder_Sapling" in nm or "GE137" in nm:
                isinst = isinstance(c, unreal.InstancedStaticMeshComponent)
                n = c.get_instance_count() if isinst else 1
                key = (nm, a.get_actor_label(), c.get_name(), c.get_class().get_name(), str(c.get_collision_enabled()), str(c.get_collision_profile_name()))
                rows[key][0] += n
                rows[key][1] += 1
                if isinst:
                    for i in range(0, n, max(1, n//20)):
                        s = c.get_instance_transform(i, True).scale3d
                        scales[nm].append(round(s.z, 2))
                else:
                    scales[nm].append(round(a.get_actor_scale3d().z, 2))
    for k, v in sorted(rows.items()):
        P("ROW", k, "count", v[0])
    for nm, s in scales.items():
        P("SCALE", nm, "min", min(s), "max", max(s), "samples", sorted(set(s))[:25])
    # levels / streaming
    w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    P("WORLD", w.get_name())
    try:
        for lv in w.get_editor_property("streaming_levels"):
            P("STREAM", lv.get_world_asset_package_name(), lv.is_level_loaded())
    except Exception as e:
        P("stream err", e)
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\final_counts.txt","w",encoding="utf-8").write("\n".join(OUT))

