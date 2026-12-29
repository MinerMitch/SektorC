import unreal
pa = unreal.load_asset("/Game/Vehicles/OffroadCar/SKM_Offroad_PhysicsAsset")
n = 0
for obj in unreal.ObjectIterator(unreal.BodySetup):
    if obj.get_outer() == pa:
        n += 1
        ag = obj.get_editor_property("agg_geom")
        info = []
        for sp in ag.get_editor_property("sphyl_elems"):
            info.append(("sphyl", str(sp.get_editor_property("center")), round(sp.get_editor_property("radius"),1), round(sp.get_editor_property("length"),1), str(sp.get_editor_property("rotation"))))
        for sp in ag.get_editor_property("sphere_elems"):
            info.append(("sph", str(sp.get_editor_property("center")), round(sp.get_editor_property("radius"),1)))
        for bx in ag.get_editor_property("box_elems"):
            info.append(("box", str(bx.get_editor_property("center")), round(bx.get_editor_property("x"),1), round(bx.get_editor_property("y"),1), round(bx.get_editor_property("z"),1), str(bx.get_editor_property("rotation"))))
        print(obj.get_name(), obj.get_class().get_name(), "bone", obj.get_editor_property("bone_name"), info, "convex", len(ag.get_editor_property("convex_elems")))
print("bodies", n)
