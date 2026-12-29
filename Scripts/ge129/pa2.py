import unreal
for path in ["/Game/Vehicles/OffroadCar/SKM_Offroad_PhysicsAsset"]:
    pa = unreal.load_asset(path)
    for obj in unreal.ObjectIterator(unreal.BodySetup):
        if obj.get_outer() == pa:
            ag = obj.get_editor_property("agg_geom")
            bi = obj.get_editor_property("default_instance")
            print(obj.get_editor_property("bone_name"), "convex", len(ag.get_editor_property("convex_elems")), "inst coll", bi.get_editor_property("collision_enabled"), bi.get_editor_property("collision_profile_name"))
            for cv in ag.get_editor_property("convex_elems"):
                print("   convex props", [p for p in dir(cv) if not p.startswith("_")])
                for p in ["elem_box", "transform"]:
                    try: print("   ", p, cv.get_editor_property(p))
                    except Exception as e: print("   ", p, "ERR")
# sports car physics asset
sk = unreal.load_asset("/Game/Vehicles/SportsCar/SKM_SportsCar") 
