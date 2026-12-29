import unreal
for p in ["/Game/SektorC/UE5_AAA_Upgrade/Vehicles/BP_SektorC_Offroad_Patrol", "/Game/VehicleTemplate/Blueprints/OffroadCar/BP_VehicleAdvOffroadCar", "/Game/VehicleTemplate/Blueprints/BP_VehicleAdvPawnBase"]:
    bp = unreal.load_asset(p)
    print("==", p, bp)
    try:
        gen = unreal.BlueprintEditorLibrary.generated_class(bp)
    except Exception as e:
        gen = bp.generated_class()
    cdo = unreal.get_default_object(gen)
    print("  parent", unreal.get_type_from_class(gen) if hasattr(unreal,'get_type_from_class') else "", cdo.get_class())
    for c in cdo.get_components_by_class(unreal.ActorComponent):
        extra = ""
        if isinstance(c, unreal.PrimitiveComponent):
            extra = " coll=%s prof=%s vis=%s" % (c.get_collision_enabled(), c.get_collision_profile_name(), c.is_visible())
            if isinstance(c, unreal.StaticMeshComponent) and c.static_mesh: extra += " mesh=" + c.static_mesh.get_name()
        print("   ", c.get_name(), c.get_class().get_name(), extra)
    try:
        print("  tick", cdo.get_editor_property("primary_actor_tick").get_editor_property("start_with_tick_enabled"))
    except Exception as e: print(e)
