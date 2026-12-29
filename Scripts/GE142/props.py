import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = [a for a in eas.get_all_level_actors() if a]
for a in acts:
    cn = a.get_class().get_name()
    if cn in ("BP_AAA_TrafficManager_C","BP_AAA_TrafficVehicle_C") and (cn=="BP_AAA_TrafficManager_C" or a.get_actor_label()=="GE127_TrafficVeh_01"):
        cls = a.get_class()
        print("==", a.get_actor_label(), cn, cls.get_path_name())
        try:
            print(" parent", unreal.get_type_from_class(cls))
        except Exception as e:
            print(" perr", e)
        for p in dir(a):
            if p.startswith("_"): continue
            try:
                v = a.get_editor_property(p)
            except Exception:
                continue
            s = str(v)
            if len(s) > 200: s = s[:200] + "..."
            print("  P", p, "=", s)
        print(" hidden_in_game", a.get_editor_property("hidden"))
# blueprint asset parents
for bp in ("/Game/SektorC",):
    pass
ar = unreal.AssetRegistryHelpers.get_asset_registry()
for name in ("BP_AAA_TrafficManager","BP_AAA_TrafficVehicle","BP_AAA_TrafficLane"):
    for ad in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine","Blueprint")):
        if str(ad.asset_name)==name:
            print("BP", ad.package_name, ad.get_tag_value("ParentClass"), ad.get_tag_value("NativeParentClass"))
