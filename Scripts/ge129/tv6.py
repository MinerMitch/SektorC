
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
for l in ("GE127_Lane_Salzstrasse_NE","GE127_Lane_Salzstrasse_SW","GE127_Lane_Bergstrasse_NW","GE127_Lane_Bergstrasse_SE"):
    sp=acts[l].get_component_by_class(unreal.SplineComponent)
    mats={}
    d=0
    while d<=sp.get_spline_length():
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        h=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(p.x,p.y,p.z+250), unreal.Vector(p.x,p.y,p.z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        for hh in h or []:
            t=hh.to_tuple(); m=t[10].get_material(0); k=(t[9].get_actor_label()[:20], m.get_name() if m else None); mats[k]=mats.get(k,0)+1; break
        d+=250
    print(l, mats)
for k in ("BP_Auto_Salzstrasse37","BP_SektorC_Offroad_Salzstrasse37"):
    p=acts[k].get_actor_location()
    for l in ("GE127_Lane_Salzstrasse_NE","GE127_Lane_Salzstrasse_SW"):
        sp=acts[l].get_component_by_class(unreal.SplineComponent)
        q=sp.find_location_closest_to_world_location(p, unreal.SplineCoordinateSpace.WORLD)
        print(k, l, round(math.hypot(q.x-p.x,q.y-p.y)))
    o,e=acts[k].get_actor_bounds(False); print("  bounds ext", e)
