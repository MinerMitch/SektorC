
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
lanes=sorted([l for l in acts if "TrafficLane" in acts[l].get_class().get_name()])
def ends(l):
    sp=acts[l].get_component_by_class(unreal.SplineComponent)
    L=sp.get_spline_length()
    return sp.get_location_at_distance_along_spline(0, unreal.SplineCoordinateSpace.WORLD), sp.get_location_at_distance_along_spline(L, unreal.SplineCoordinateSpace.WORLD), L
E={l:ends(l) for l in lanes}
for l in lanes:
    s,e,L=E[l]
    print(l, "start", (round(s.x),round(s.y)), "end", (round(e.x),round(e.y)))
    for m in lanes:
        if m==l: continue
        for nm,q in (("start",E[m][0]),("end",E[m][1])):
            d=math.hypot(q.x-e.x,q.y-e.y)
            if d<3000: print("    end near", m, nm, round(d))
# duplicate check cityring
a=acts["GE127_Lane_CityRing_CCW"].get_component_by_class(unreal.SplineComponent); b=acts["GE127_Lane_CityRing_CW"].get_component_by_class(unreal.SplineComponent)
ds=[]
for i in range(0,11):
    p=a.get_location_at_distance_along_spline(a.get_spline_length()*i/10, unreal.SplineCoordinateSpace.WORLD)
    q=b.find_location_closest_to_world_location(p, unreal.SplineCoordinateSpace.WORLD)
    ds.append(round(math.hypot(p.x-q.x,p.y-q.y)))
print("cityring lateral sep", ds)
