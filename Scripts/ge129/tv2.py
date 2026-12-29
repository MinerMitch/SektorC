
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
lanes=sorted([l for l in acts if "TrafficLane" in acts[l].get_class().get_name()])
for l in lanes:
    sp=acts[l].get_component_by_class(unreal.SplineComponent)
    try: ln=acts[l].get_editor_property("lane_name")
    except Exception: ln=""
    print("LANE", l, ln, round(sp.get_spline_length()/100), sp.get_number_of_spline_points(), acts[l].get_folder_path())
for v in sorted([l for l in acts if "TrafficVeh" in l]):
    a=acts[v]; p=a.get_actor_location()
    best=[]
    for l in lanes:
        sp=acts[l].get_component_by_class(unreal.SplineComponent)
        q=sp.find_location_closest_to_world_location(p, unreal.SplineCoordinateSpace.WORLD)
        best.append((round(math.hypot(q.x-p.x,q.y-p.y)/100), l))
    best.sort()
    print(v, round(p.x), round(p.y), round(p.z), best[:2], a.is_hidden_ed(), a.get_folder_path())
