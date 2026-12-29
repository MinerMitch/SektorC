
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
P={k:acts[k].get_actor_location() for k in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37")}
for k,q in P.items(): print(k, q, acts[k].get_actor_rotation())
for v in sorted([l for l in acts if "TrafficVeh" in l]):
    p=acts[v].get_actor_location()
    print(v, {k[:12]: round(math.hypot(p.x-q.x,p.y-q.y)) for k,q in P.items()}, round(acts[v].get_actor_rotation().yaw))
for l in ("GE127_Lane_Salzstrasse_NE","GE127_Lane_Salzstrasse_SW","GE127_Lane_Bergstrasse_NW","GE127_Lane_Bergstrasse_SE"):
    sp=acts[l].get_component_by_class(unreal.SplineComponent)
    pts=[sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in (0, sp.get_number_of_spline_points()-1)]
    print(l, [(round(p.x),round(p.y),round(p.z)) for p in pts], sp.is_closed_loop())
    # asphalt check
    bad=0; n=0; d=0
    while d<=sp.get_spline_length():
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        h=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(p.x,p.y,p.z+250), unreal.Vector(p.x,p.y,p.z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        top=None
        for hh in h or []:
            t=hh.to_tuple(); m=t[10].get_material(0); top=(t[9].get_actor_label(), m.get_name() if m else None); break
        n+=1
        if not top or not top[1] or not any(s in top[1] for s in ("sphalt","Fahrbahn","Pflaster","Strasse","Kopfstein")): bad+=1; print("   bad", round(d/100), top)
        d+=500
    print("   samples", n, "bad", bad)
for l in acts:
    if "TrafficVeh" in l: continue
    if acts[l].get_class().get_name().startswith("BP_") and ("Auto" in l or "Car" in l or "Veh" in l or "Park" in l):
        p=acts[l].get_actor_location(); print("OTHER", l, acts[l].get_class().get_name(), round(p.x), round(p.y))
