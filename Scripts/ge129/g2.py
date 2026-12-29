
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sp={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE129_Lane_B95_in"].get_component_by_class(unreal.SplineComponent)
for dm in range(2020,2140,5):
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    r=sp.get_right_vector_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    row=[]
    for off in range(-900,901,100):
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(p.x+r.x*off,p.y+r.y*off,p.z+1500), unreal.Vector(p.x+r.x*off,p.y+r.y*off,p.z-100), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        s=""
        for h in hits or []:
            t=h.to_tuple(); lab=(t[9].get_actor_label() if t[9] else "")
            if "Guard" in lab or "Mast" in lab or "Lamp" in lab or "Light" in lab or t[5].z>p.z+40:
                s+=lab[:22]+"@%d"%t[5].z
        row.append("%d:%s"%(off,s) if s else "")
    print(dm, [x for x in row if x])
