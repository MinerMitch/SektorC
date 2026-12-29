
import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts={a.get_actor_label():a for a in eas.get_all_level_actors()}
ign=[a for l,a in acts.items() if "TrafficVeh" in l or "TrafficLane" in a.get_class().get_name()]
sp=acts["GE127_Lane_CityRing_CCW"].get_component_by_class(unreal.SplineComponent)
p=sp.get_location_at_distance_along_spline(341*100, unreal.SplineCoordinateSpace.WORLD)
f=sp.get_direction_at_distance_along_spline(341*100, unreal.SplineCoordinateSpace.WORLD)
r=sp.get_right_vector_at_distance_along_spline(341*100, unreal.SplineCoordinateSpace.WORLD)
for s in range(-1500,3501,250):
  row=[]
  for off in (-500,0,500,900,-900):
    x=p.x+f.x*s+r.x*off; y=p.y+f.y*s+r.y*off
    hits=unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,p.z+500), unreal.Vector(x,y,p.z-500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ign, unreal.DrawDebugTrace.NONE, True)
    o=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        o.append("%d/%s/%s"%(t[5].z,(t[9].get_actor_label() if t[9] else "")[:12],(m.get_path_name() if m else "None")[-40:]))
    row.append("%d:"%off+";".join(o[:2]))
  print(s, " | ".join(row))
