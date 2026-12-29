
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l]
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in","GE129_Lane_A72_south","GE129_Lane_A72_north"]
def hits_at(x,y,ztop,zbot):
    hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,ztop), unreal.Vector(x,y,zbot), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    out=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        out.append((t[5].z, t[9].get_actor_label(), m.get_name() if m else ""))
    return out
for lab in lanes:
    a=acts[lab]; sp=a.get_component_by_class(unreal.SplineComponent)
    n=sp.get_number_of_spline_points()
    changed=0; miss=[]
    for i in range(n):
        p=sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD)
        hs=hits_at(p.x,p.y,p.z+150,p.z-300)
        cand=[h for h in hs if ("sphalt" in h[2] or "Fahrbahn" in h[2] or "Crosswalk" in h[2])]
        if not cand:
            # maybe overhead? trace deeper from below top
            hs2=hits_at(p.x,p.y,p.z-20,p.z-1500)
            cand=[h for h in hs2 if "sphalt" in h[2]]
        if not cand:
            miss.append((i, round(p.x), round(p.y), round(p.z), [(round(h[0]),h[1][:24],h[2][:20]) for h in hs[:2]]))
            continue
        z=min(cand,key=lambda h:abs(h[0]-p.z))[0]
        if abs(z+2.0-p.z)>3:
            sp.set_location_at_spline_point(i, unreal.Vector(p.x,p.y,z+2.0), unreal.SplineCoordinateSpace.WORLD, False)
            changed+=1
    sp.update_spline()
    print(lab, "pts", n, "changed", changed, "miss", len(miss), miss[:6])
