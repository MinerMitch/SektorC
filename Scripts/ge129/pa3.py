import unreal
pa = unreal.load_asset("/Game/Vehicles/OffroadCar/SKM_Offroad_PhysicsAsset")
for obj in unreal.ObjectIterator(unreal.BodySetup):
    if obj.get_outer() == pa and str(obj.get_editor_property("bone_name")) == "OffroadCar":
        ag = obj.get_editor_property("agg_geom")
        for cv in ag.get_editor_property("convex_elems"):
            print(cv.export_text()[:3000])
        for bx in ag.get_editor_property("box_elems"):
            print(bx.export_text())
pa2 = unreal.load_asset("/Game/Vehicles/SportsCar/PA_SportsCar")
for obj in unreal.ObjectIterator(unreal.BodySetup):
    if obj.get_outer() == pa2:
        ag = obj.get_editor_property("agg_geom")
        bi = obj.get_editor_property("default_instance")
        print("SPORTS", obj.get_editor_property("bone_name"), "sph", len(ag.get_editor_property("sphere_elems")), "box", len(ag.get_editor_property("box_elems")), "sphyl", len(ag.get_editor_property("sphyl_elems")), "convex", len(ag.get_editor_property("convex_elems")), bi.get_editor_property("collision_enabled"))
        for bx in ag.get_editor_property("box_elems"):
            print("   ", bx.export_text())
        for cv in ag.get_editor_property("convex_elems"):
            print("   cv", cv.export_text()[:1500])
