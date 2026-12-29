
import unreal, json
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
L = json.load(open("D:/SektorC/Scripts/ge129/lanes_pts.json"))
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
# record original cityring splines once
orig = {}
for lab in ("GE127_Lane_CityRing_CCW","GE127_Lane_CityRing_CW"):
    sp = acts[lab].get_component_by_class(unreal.SplineComponent)
    orig[lab] = dict(pts=[[p.x,p.y,p.z] for p in (sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD) for i in range(sp.get_number_of_spline_points()))], name=acts[lab].get_editor_property("lane_name"), limit=acts[lab].get_editor_property("speed_limit_cm_s"))
json.dump(orig, open("D:/SektorC/Backups/GE129/cityring_lanes_orig.json","w"))

def set_lane(actor, pts, name, limit):
    sp = actor.get_component_by_class(unreal.SplineComponent)
    sp.set_closed_loop(False, False)
    sp.clear_spline_points(False)
    for p in pts:
        sp.add_spline_point(unreal.Vector(p[0], p[1], p[2] + 2.0), unreal.SplineCoordinateSpace.WORLD, False)
    sp.set_closed_loop(False, True)
    sp.update_spline()
    actor.set_editor_property("lane_name", name)
    actor.set_editor_property("closed_loop", False)
    actor.set_editor_property("speed_limit_cm_s", limit)
    actor.set_folder_path("GE129_TrafficLanes")
    return sp.get_spline_length()

mapping = [
    ("GE127_Lane_CityRing_CCW", "LeipzigerB95_out", "GE129_Lane_LeipzigerStr_out", 1100.0),
    ("GE127_Lane_CityRing_CW", "LeipzigerB95_in", "GE129_Lane_LeipzigerStr_in", 1100.0),
]
src = acts["GE127_Lane_CityRing_CCW"]
new = [("GE129_Lane_B95_out","B95_A72_out",1400.0),("GE129_Lane_B95_in","B95_A72_in",1400.0),("GE129_Lane_A72_south","A72_south",2500.0),("GE129_Lane_A72_north","A72_north",2500.0)]
for lab,key,limit in new:
    if lab in acts:
        a = acts[lab]
    else:
        a = eas.duplicate_actor(src)
        a.set_actor_label(lab)
    acts[lab] = a
    mapping.append((lab,key,lab,limit))
for lab,key,name,limit in mapping:
    ln = set_lane(acts[lab], L[key], name, limit)
    print(lab, name, "pts", len(L[key]), "len m", round(ln/100))

lanes = {k: acts[v] for k,v in dict(salzNE="GE127_Lane_Salzstrasse_NE", salzSW="GE127_Lane_Salzstrasse_SW", bergSE="GE127_Lane_Bergstrasse_SE", bergNW="GE127_Lane_Bergstrasse_NW",
    leipOut="GE127_Lane_CityRing_CCW", leipIn="GE127_Lane_CityRing_CW", b95Out="GE129_Lane_B95_out", b95In="GE129_Lane_B95_in", a72S="GE129_Lane_A72_south", a72N="GE129_Lane_A72_north").items()}
assign = {
 "salzNE":[1,2,3,4], "salzSW":[6,7,8,9], "bergSE":[11,12,13], "bergNW":[15,16,17],
 "leipOut":[5,10,14], "leipIn":[18,19,20], "b95Out":[21,22,23], "b95In":[24,25,26], "a72S":[27], "a72N":[28]}
# NOTE assignment counts: check
for key, ids in assign.items():
    lane = lanes[key]
    ln = lane.get_component_by_class(unreal.SplineComponent).get_spline_length()
    n = len(ids)
    for j, vid in enumerate(ids):
        v = acts["GE127_TrafficVeh_%02d" % vid]
        v.set_editor_property("assigned_lane", lane)
        dist = ln * (j + 0.5) / n
        v.set_editor_property("distance_along_lane", dist)
        loc = lane.get_component_by_class(unreal.SplineComponent).get_location_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
        rot = lane.get_component_by_class(unreal.SplineComponent).get_rotation_at_distance_along_spline(dist, unreal.SplineCoordinateSpace.WORLD)
        v.set_actor_location_and_rotation(unreal.Vector(loc.x, loc.y, loc.z + v.get_editor_property("ground_z_offset_cm")), unreal.Rotator(0.0, 0.0, rot.yaw), False, True)
        print("veh", vid, key, round(dist/100), (round(loc.x), round(loc.y), round(loc.z)))
print("total", sum(len(v) for v in assign.values()), sorted(i for v in assign.values() for i in v))
