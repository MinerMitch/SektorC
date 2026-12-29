
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sp={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE129_Lane_B95_in"].get_component_by_class(unreal.SplineComponent)
objs=[unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY3, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY4, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY5, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY6]
found={}
for dm10 in range(19500,22500,25):
    dm=dm10/10.0
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    r=sp.get_right_vector_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    f=sp.get_direction_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    for off in range(-1600,1601,50):
        x=p.x+r.x*off; y=p.y+r.y*off
        for z in (30,60,90):
            # horizontal trace across, short, along right
            h=unreal.SystemLibrary.line_trace_single_for_objects(w, unreal.Vector(x-r.x*30,y-r.y*30,p.z+z), unreal.Vector(x+r.x*30,y+r.y*30,p.z+z), objs, True, [], unreal.DrawDebugTrace.NONE, True)
            if h:
                t=h.to_tuple(); lab=t[9].get_actor_label() if t[9] else ""
                found.setdefault(lab,[]).append((dm,off,z))
for k,v in found.items():
    print(k,len(v), v[:3], v[-3:])
