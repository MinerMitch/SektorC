
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l]
def st(x,y,z):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,z+250), unreal.Vector(x,y,z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((round(t[5].z), t[9].get_actor_label()[:26], (m.get_name() if m else "")[:20]))
    return out[:3]
checks={"GE127_Lane_CityRing_CW":range(120,141,5),"GE129_Lane_B95_out":list(range(0,31,5))+list(range(2655,2686,5)),"GE129_Lane_B95_in":range(695,716,5)}
for lab,ds in checks.items():
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    for dd in ds:
        p=sp.get_location_at_distance_along_spline(dd*100, unreal.SplineCoordinateSpace.WORLD)
        print(lab, dd, round(p.z), st(p.x,p.y,p.z))
