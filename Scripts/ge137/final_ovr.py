import unreal
OUT=[]
def P(*a):
    OUT.append(" ".join(str(x) for x in a))
try:
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in eas.get_all_level_actors():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            sm = c.get_editor_property("static_mesh")
            if not sm: continue
            nm = sm.get_name()
            if "SM_GTA_Tree_Pine" in nm or "Strauch_Alder_Sapling" in nm:
                ov = [m.get_path_name() if m else None for m in c.get_editor_property("override_materials")]
                if ov or isinstance(a, unreal.StaticMeshActor) is False and not isinstance(c, unreal.InstancedStaticMeshComponent):
                    P("OVR", a.get_actor_label(), nm, ov, "hidden", c.get_editor_property("hidden_in_game"), "vis", c.is_visible())
                if not isinstance(c, unreal.InstancedStaticMeshComponent):
                    pass
    # foliage types?
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    for n in ["Sapling_02", "Sapling_03", "Forest_04"]:
        sm = unreal.load_asset("/Game/CommonHazel/Geometry/SimpleWind/SM_CommonHazel_" + n)
        b = sm.get_bounding_box()
        bs = sm.get_editor_property("body_setup")
        agg = bs.get_editor_property("agg_geom")
        P("SRC", n, "h", round(b.max.z-b.min.z), "xy", round(b.max.x-b.min.x), round(b.max.y-b.min.y), "convex", len(list(agg.get_editor_property("convex_elems"))), "sphyl", len(list(agg.get_editor_property("sphyl_elems"))), [(str(m.material_slot_name), m.material_interface.get_name() if m.material_interface else None) for m in sm.static_materials])
    # check material overrides summary
    cnt = 0
    for a in eas.get_all_level_actors():
        if a.get_class().get_name() in ("InstancedFoliageActor",):
            P("IFA", a.get_actor_label())
except Exception:
    import traceback
    P(traceback.format_exc())
open(r"D:\SektorC\Scripts\ge137\final_ovr.txt","w",encoding="utf-8").write("\n".join(OUT))

