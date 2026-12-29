import unreal
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
assert not les.is_in_play_in_editor()
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
mgr = acts["GE127_AAA_TrafficManager"]
print("MGR_BEFORE bEnableTraffic =", mgr.get_editor_property("bEnableTraffic"))
mgr.set_editor_property("bEnableTraffic", False)
print("MGR_AFTER bEnableTraffic =", mgr.get_editor_property("bEnableTraffic"))

targets = {
 "SC_PlayerStart_Salzstrasse37": ((-16559.3075, -7214.895, 2044.8), (0.0, -30.65, 0.0)),
 "BP_Auto_Salzstrasse37": ((-16058.330324, -5484.41343, 1996.082784), (0.0, -169.0, 0.0)),
 "BP_SektorC_Offroad_Salzstrasse37": ((-16150.067115, -5152.774528, 1992.304409), (0.0, -169.0, 0.0)),
}
for n,(loc,rot) in targets.items():
    a = acts[n]
    a.set_actor_location_and_rotation(unreal.Vector(*loc), unreal.Rotator(roll=rot[2], pitch=rot[0], yaw=rot[1]), False, True)

v = acts.get("BP_Offroad_Salzstrasse37_Vorlage")
if v:
    print("DESTROY Vorlage", v.get_class().get_name(), eas.destroy_actor(v))

acts = {a.get_actor_label(): a for a in eas.get_all_level_actors() if a}
ignore = [acts[n] for n in targets if n in acts]
for n in targets:
    a = acts[n]
    l = a.get_actor_location(); r = a.get_actor_rotation()
    print("NOW|%s|%s|(%.6f, %.6f, %.6f)|p=%.3f y=%.3f r=%.3f" % (n, a.get_class().get_name(), l.x, l.y, l.z, r.pitch, r.yaw, r.roll))
    res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(l.x, l.y, l.z+300), unreal.Vector(l.x, l.y, l.z-600), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    for h in res or []:
        t = h.to_tuple()
        if t[0]:
            print("   GROUND", t[9].get_actor_label() if t[9] else "?", "z=%.2f" % t[4].z, "delta=%.2f" % (l.z - t[4].z))
            break
print("VORLAGE_PRESENT", "BP_Offroad_Salzstrasse37_Vorlage" in acts)
ps = [a for a in acts.values() if isinstance(a, unreal.PlayerStart)]
print("PLAYERSTARTS", [a.get_actor_label() for a in ps])
print("WHEELED", [(a.get_actor_label(), a.get_class().get_name()) for a in acts.values() if isinstance(a, unreal.WheeledVehiclePawn)])
print("TRAFFIC_VEH_EDITOR", sum(1 for a in acts.values() if a.get_class().get_name()=="BP_AAA_TrafficVehicle_C"))
print("LANES", sum(1 for a in acts.values() if a.get_class().get_name()=="BP_AAA_TrafficLane_C"))
print("PEDS", sum(1 for a in acts.values() if a.get_class().get_name()=="BP_AAA_Pedestrian_C"))
