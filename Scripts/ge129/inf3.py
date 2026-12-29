
import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
sp=acts["GE127_Lane_CityRing_CCW"].get_component_by_class(unreal.SplineComponent)
r=sp.get_right_vector_at_distance_along_spline(26516, unreal.SplineCoordinateSpace.WORLD)
f=sp.get_direction_at_distance_along_spline(26516, unreal.SplineCoordinateSpace.WORLD)
print("right", r, "fwd", f)
cx,cy,cz=-79485.16,-38353.82,3880
for off in range(-1600,1601,100):
    x=cx+r.x*off; y=cy+r.y*off
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,cz+600), unreal.Vector(x,y,cz-300), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    s=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        s.append((round(t[5].z), (t[9].get_actor_label() if t[9] else "")[:24], (m.get_name() if m else "")[:22]))
    print(off, s[:2])
