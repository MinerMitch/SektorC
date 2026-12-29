
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
sp=acts["GE127_Lane_CityRing_CCW"].get_component_by_class(unreal.SplineComponent)
p=sp.get_location_at_distance_along_spline(26500, unreal.SplineCoordinateSpace.WORLD)
c=acts["HISM_NWO_Infotafel"]
for comp in c.get_components_by_class(unreal.InstancedStaticMeshComponent):
    for i in range(comp.get_instance_count()):
        t=comp.get_instance_transform(i, True)
        l=t.translation
        d=math.hypot(l.x-p.x,l.y-p.y)
        if d<1500:
            o=comp.static_mesh.get_bounds()
            print(i, round(l.x), round(l.y), round(l.z), "dist", round(d), "mesh", comp.static_mesh.get_name(), "extent", o.box_extent, "scale", t.scale3d, "yaw", t.rotation.rotator().yaw)
print("lane pt", p)
# building vorort instances near B95 flags
for lab,lane,dm in (("GE129_Lane_B95_out",None,267000),("GE129_Lane_B95_in",None,71200)):
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    p=sp.get_location_at_distance_along_spline(dm, unreal.SplineCoordinateSpace.WORLD)
    c=acts.get("HISM_ChemnitzWest_Gebaeude_vorort")
    for comp in c.get_components_by_class(unreal.InstancedStaticMeshComponent):
        for i in range(comp.get_instance_count()):
            t=comp.get_instance_transform(i, True); l=t.translation
            dd=math.hypot(l.x-p.x,l.y-p.y)
            if dd<4000:
                b=comp.static_mesh.get_bounds()
                print(lab, i, round(l.x), round(l.y), round(l.z), "dist", round(dd), comp.static_mesh.get_name(), "ext", b.box_extent, "origin", b.origin, "scale", t.scale3d, "yaw", round(t.rotation.rotator().yaw,1))
    print("lane", lab, p)
