
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in","GE129_Lane_A72_south","GE129_Lane_A72_north"]
spl={l:acts[l].get_component_by_class(unreal.SplineComponent) for l in lanes}
for l in lanes:
    a=acts[l]
    props={}
    for pn in ("lane_name","next_lanes","next_lane","speed_limit","is_closed_loop","closed_loop"):
        try: props[pn]=a.get_editor_property(pn)
        except Exception: pass
    print(l, round(spl[l].get_spline_length()/100), spl[l].is_closed_loop(), props)
vs=sorted([l for l in acts if "TrafficVeh" in l])
print(len(vs))
players=[acts[k].get_actor_location() for k in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37")]
for v in vs:
    a=acts[v]; p=a.get_actor_location()
    lane=None
    for pn in ("lane","current_lane","traffic_lane","spline_actor"):
        try: lane=a.get_editor_property(pn); break
        except Exception: pass
    best=None
    for l in lanes:
        sp=spl[l]; k=sp.find_input_key_closest_to_world_location(p)
        q=sp.get_location_at_spline_input_key(k, unreal.SplineCoordinateSpace.WORLD)
        d=math.hypot(q.x-p.x,q.y-p.y)
        if best is None or d<best[0]: best=(d,l,sp.get_distance_along_spline_at_spline_input_key(k)/100)
    dp=min(math.hypot(p.x-q.x,p.y-q.y) for q in players)/100
    print(v, a.get_class().get_name(), lane.get_actor_label() if isinstance(lane, unreal.Actor) else lane, round(best[0]), best[1], round(best[2]), "distPlayer_m", round(dp))
