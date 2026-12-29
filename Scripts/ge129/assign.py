
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in sorted(eas.get_all_level_actors(), key=lambda a: a.get_actor_label()):
    cn = a.get_class().get_name()
    lab = a.get_actor_label()
    if "TrafficVehicle" in cn:
        al = a.get_editor_property("assigned_lane")
        print(lab, "lane", al.get_actor_label() if al else None, "dist", round(a.get_editor_property("distance_along_lane")), "speed", a.get_editor_property("cruise_speed_cm_s"), "zoff", a.get_editor_property("ground_z_offset_cm"))
    if "TrafficLane" in cn:
        print(lab, "name", a.get_editor_property("lane_name"), "closed", a.get_editor_property("closed_loop"), "limit", a.get_editor_property("speed_limit_cm_s"), "width", a.get_editor_property("lane_width_cm"), "bp", a.get_class().get_path_name())
