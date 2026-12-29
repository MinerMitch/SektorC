
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l]
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in"]
def roadz(x,y,pz,prev):
    res=[]
    for top,bot in ((pz+150,pz-300),(pz-20,pz-1500)):
        hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,top), unreal.Vector(x,y,bot), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        for h in hits or []:
            t=h.to_tuple(); m=t[10].get_material(0); mn=m.get_name() if m else ""
            if "sphalt" in mn or "Fahrbahn" in mn or "Crosswalk" in mn:
                res.append(t[5].z)
        if res: break
    if not res: return None
    ref = prev if prev is not None else pz
    return min(res,key=lambda z:abs(z-ref))
for lab in lanes:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length()
    pts=[]; d=0.0; prev=None
    while True:
        p=sp.get_location_at_distance_along_spline(min(d,ln), unreal.SplineCoordinateSpace.WORLD)
        z=roadz(p.x,p.y,p.z,prev)
        if z is None: z=p.z-2.0
        prev=z
        pts.append((p.x,p.y,z+2.0))
        if d>=ln: break
        d+=500.0
    sp.clear_spline_points(False)
    for x,y,z in pts:
        sp.add_spline_point(unreal.Vector(x,y,z), unreal.SplineCoordinateSpace.WORLD, False)
    sp.set_closed_loop(False, True)
    sp.update_spline()
    print(lab, "pts", len(pts), "len", round(sp.get_spline_length()/100))
