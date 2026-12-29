
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sp={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE129_Lane_B95_in"].get_component_by_class(unreal.SplineComponent)
objs=[unreal.ObjectTypeQuery.ECC_WORLD_STATIC]
pts=[]
for dm10 in range(20400,21000,10):
    dm=dm10/10.0
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    r=sp.get_right_vector_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    for off in range(-1800,1801,25):
        x=p.x+r.x*off; y=p.y+r.y*off
        h=unreal.SystemLibrary.line_trace_single_for_objects(w, unreal.Vector(x-r.x*20,y-r.y*20,p.z+60), unreal.Vector(x+r.x*20,y+r.y*20,p.z+60), objs, True, [], unreal.DrawDebugTrace.NONE, True)
        if h:
            t=h.to_tuple(); lab=t[9].get_actor_label() if t[9] else ""
            if "GE121" in lab: pts.append([round(t[5].x),round(t[5].y),round(t[5].z),dm,off])
json.dump(pts, open("D:/SektorC/Scripts/ge129/ghit.json","w"))
print(len(pts)); print(pts)
