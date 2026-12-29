
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
lanes=["GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW","GE129_Lane_B95_out","GE129_Lane_B95_in","GE129_Lane_A72_south","GE129_Lane_A72_north"]
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
res={}
for lab in lanes:
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    ln=sp.get_spline_length(); d=0.0
    flags=[]
    while d<=ln:
        p=sp.get_location_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        r=sp.get_right_vector_at_distance_along_spline(d, unreal.SplineCoordinateSpace.WORLD)
        found={}
        for hgt in (60,150,250):
            z=p.z+hgt
            for side in (1,-1):
                s=unreal.Vector(p.x - r.x*side*120, p.y - r.y*side*120, z)
                e=unreal.Vector(p.x + r.x*side*120, p.y + r.y*side*120, z)
                hits = unreal.SystemLibrary.line_trace_multi(w, s, e, unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
                for h in hits or []:
                    t=h.to_tuple()
                    a=t[9].get_actor_label() if t[9] else ""
                    m=t[10].get_material(0)
                    mn=m.get_name() if m else ""
                    if "sphalt" in mn or "Fahrbahn" in mn or "Crosswalk" in mn or "Markierung" in mn or "CenterDash" in a or "Gully" in a: continue
                    found[(a, t[10].get_name() if isinstance(comp:=t[10], unreal.InstancedStaticMeshComponent) else "")] = (round(t[5].x), round(t[5].y), round(t[5].z), mn)
        # vertical: object directly above lane within 3m
        hits = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(p.x,p.y,p.z+300), unreal.Vector(p.x,p.y,p.z+15), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
        for h in hits or []:
            t=h.to_tuple()
            a=t[9].get_actor_label() if t[9] else ""
            m=t[10].get_material(0); mn=m.get_name() if m else ""
            found[("VERT",a)] = (round(t[5].x), round(t[5].y), round(t[5].z), mn)
        if found:
            flags.append((round(d/100), (round(p.x),round(p.y),round(p.z)), [(k[0] if k[0]=="VERT" else "", k[1] if k[0]=="VERT" else k[0], v) for k,v in found.items()]))
        d+=200.0
    res[lab]=flags
    print("==", lab, len(flags))
    for f in flags: print("  ", f)
json.dump(res, open("D:/SektorC/Scripts/ge129/block.json","w"))
