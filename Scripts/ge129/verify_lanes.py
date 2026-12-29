
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
for a in eas.get_all_level_actors():
    lab=a.get_actor_label()
    if not (lab.startswith("GE129_Lane") or lab in ("GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW")): continue
    sp=a.get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length()
    bad=[]; n=0; d=0.0
    while d<=ln:
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(p.x,p.y,p.z+250), unreal.Vector(p.x,p.y,p.z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        top=None
        for h in hits or []:
            t=h.to_tuple(); m=t[10].get_material(0)
            top=(round(t[5].z), t[9].get_actor_label(), m.get_name() if m else None); break
        n+=1
        ok = top and top[2] and ("sphalt" in top[2] or "Fahrbahn" in top[2] or "Crosswalk" in top[2] or "Bruecken" in top[1])
        if not ok or abs(top[0]-p.z)>40:
            bad.append((round(d/100), (round(p.x),round(p.y),round(p.z)), top))
        d+=500.0
    print(a.get_actor_label(), a.get_editor_property("lane_name"), "samples", n, "bad", len(bad))
    for b in bad[:15]: print("   ", b)
