
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
lanes = {}
for a in eas.get_all_level_actors():
    lab = a.get_actor_label()
    if "TrafficLane" in a.get_class().get_name() or "TrafficManager" in a.get_class().get_name() or "TrafficVehicle" in a.get_class().get_name():
        lanes[lab] = a
for lab, a in sorted(lanes.items()):
    if "TrafficVehicle" in a.get_class().get_name() and not lab.endswith("_01"): continue
    props = {}
    for p in dir(a):
        pass
    print("==", lab, a.get_class().get_name())
    for comp in a.get_components_by_class(unreal.SplineComponent):
        n = comp.get_number_of_spline_points()
        pts = [comp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in range(n)]
        print("  spline", comp.get_name(), n, "closed", comp.is_closed_loop(), "len", round(comp.get_spline_length()), [(round(p.x), round(p.y), round(p.z)) for p in pts][:40])
# properties via editor properties listing
a = lanes.get("GE127_Lane_Salzstrasse_NE")
print([p for p in dir(a) if not p.startswith("_")])
