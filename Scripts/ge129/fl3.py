
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
for lab,rng in (("GE129_Lane_B95_out",range(1360,1400,2)),("GE129_Lane_B95_in",range(2055,2095,2))):
    sp=acts[lab].get_component_by_class(unreal.SplineComponent)
    for dm in rng:
        p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
        r=sp.get_right_vector_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
        out=[]
        for hgt in (40,80,120):
            z=p.z+hgt
            for side in (1,-1):
                s=unreal.Vector(p.x,p.y,z); e=unreal.Vector(p.x+r.x*side*900,p.y+r.y*side*900,z)
                hits=unreal.SystemLibrary.line_trace_multi(w,s,e,unreal.TraceTypeQuery.ECC_VISIBILITY,True,ign,unreal.DrawDebugTrace.NONE,True)
                for h in hits or []:
                    t=h.to_tuple(); al=t[9].get_actor_label() if t[9] else ""
                    if "Guard" in al or "Rail" in al or "Barrier" in al:
                        d=side*round(((t[5].x-p.x)**2+(t[5].y-p.y)**2)**0.5)
                        out.append("%d@%d"%(d,hgt))
        print(lab[-7:], dm, sorted(set(out)))
