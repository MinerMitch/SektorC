
import unreal
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
for v in sorted([l for l in acts if "TrafficVeh" in l]):
    a=acts[v]; al=a.get_editor_property("assigned_lane")
    print(v, al.get_actor_label() if al else None, round(a.get_editor_property("distance_along_lane")), a.get_editor_property("cruise_speed_cm_s"), a.get_editor_property("ground_z_offset_cm"))
for l in sorted([l for l in acts if "TrafficLane" in acts[l].get_class().get_name()]):
    a=acts[l]; print(l, a.get_editor_property("closed_loop"), a.get_editor_property("lane_width_cm"), a.get_editor_property("speed_limit_cm_s"))
