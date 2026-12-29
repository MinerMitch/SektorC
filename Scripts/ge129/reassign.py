
import unreal, math
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
for vid, lab in ((22,"GE129_Lane_A72_south"),(25,"GE129_Lane_A72_north")):
    lane = acts[lab]; sp = lane.get_component_by_class(unreal.SplineComponent)
    ln = sp.get_spline_length()
    v = acts["GE127_TrafficVeh_%02d" % vid]
    dist = ln * 0.25 if vid==22 else ln*0.75
    v.set_editor_property("assigned_lane", lane)
    v.set_editor_property("distance_along_lane", dist)
    loc = sp.get_location_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
    rot = sp.get_rotation_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
    v.set_actor_location_and_rotation(unreal.Vector(loc.x, loc.y, loc.z + v.get_editor_property("ground_z_offset_cm")), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
# re-space b95
for ids, lab in (((21,23),"GE129_Lane_B95_out"),((24,26),"GE129_Lane_B95_in")):
    lane = acts[lab]; sp = lane.get_component_by_class(unreal.SplineComponent)
    ln = sp.get_spline_length()
    for j, vid in enumerate(ids):
        v = acts["GE127_TrafficVeh_%02d" % vid]
        dist = ln * (j + 0.5) / 2
        v.set_editor_property("distance_along_lane", dist)
        loc = sp.get_location_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
        rot = sp.get_rotation_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
        v.set_actor_location_and_rotation(unreal.Vector(loc.x, loc.y, loc.z + v.get_editor_property("ground_z_offset_cm")), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
cars = [acts["BP_Auto_Salzstrasse37"].get_actor_location(), acts["BP_SektorC_Offroad_Salzstrasse37"].get_actor_location()]
from collections import Counter
cnt=Counter()
for i in range(1,29):
    v = acts["GE127_TrafficVeh_%02d" % i]
    l = v.get_actor_location()
    lane = v.get_editor_property("assigned_lane")
    cnt[lane.get_editor_property("lane_name")] += 1
    dmin = min(math.dist((l.x,l.y),(c.x,c.y)) for c in cars)
    # verify ground under vehicle
    hits = unreal.SystemLibrary.line_trace_multi(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(), unreal.Vector(l.x,l.y,l.z+300), unreal.Vector(l.x,l.y,l.z-400), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [v], unreal.DrawDebugTrace.NONE, True)
    g=[]
    for h in hits or []:
        t=h.to_tuple(); m=t[10].get_material(0)
        g.append((round(t[5].z), t[9].get_actor_label()[:28], m.get_name() if m else None))
    print(i, lane.get_editor_property("lane_name"), (round(l.x),round(l.y),round(l.z)), "distToPlayerCars_m", round(dmin/100,1), g[:3])
print(cnt)
