
import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
def st(x,y,z0,z1):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z0), unreal.Vector(x,y,z1), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((round(t[5].z), (t[9].get_actor_label() if t[9] else "")[:22], (m.get_name() if m else "")[:16]))
    return out[:2]
for lab,dms in (("GE127_Lane_CityRing_CCW",[336,340,342,344,348]),("GE127_Lane_CityRing_CCW",[1718,1722,1726,1730,1736]),("GE129_Lane_B95_out",[1376,1380,1382,1386]),("GE129_Lane_B95_in",[2068,2072,2074,2078]),("GE129_Lane_B95_out",[324,328,332]),("GE129_Lane_B95_in",[3288,3292,3296])):
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    for dm in dms:
        p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
        r=sp.get_right_vector_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
        print(lab[-8:], dm, round(p.z), [(off, st(p.x+r.x*off,p.y+r.y*off,p.z+400,p.z-300)) for off in range(-700,701,100)])
