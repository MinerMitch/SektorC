
import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
sp={a.get_actor_label():a for a in eas.get_all_level_actors()}["GE129_Lane_B95_in"].get_component_by_class(unreal.SplineComponent)
found={}
for dm10 in range(20000,21800,50):
    dm=dm10/10
    p=sp.get_location_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    r=sp.get_right_vector_at_distance_along_spline(dm*100, unreal.SplineCoordinateSpace.WORLD)
    for off in range(-1500,1501,50):
        x=p.x+r.x*off; y=p.y+r.y*off
        hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,p.z+2500), unreal.Vector(x,y,p.z-50), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [], unreal.DrawDebugTrace.NONE, True)
        for h in hits or []:
            t=h.to_tuple(); lab=(t[9].get_actor_label() if t[9] else "")
            if "Guard" in lab:
                found.setdefault(lab,[]).append((dm, off, round(t[5].z-p.z)))
for k,v in found.items():
    print(k, len(v)); 
    for e in v[::max(1,len(v)//40)]: print("  ",e)
# also probe component collision settings
for a in eas.get_all_level_actors():
    if "Guard" in a.get_actor_label():
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            print(a.get_actor_label(), c.get_collision_enabled(), c.get_collision_profile_name())
