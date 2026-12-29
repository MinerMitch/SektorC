
import unreal, builtins
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
les.editor_request_begin_play()
log = []
def sample(dt):
    gw = ues.get_game_world()
    if not gw: return
    t = unreal.GameplayStatics.get_time_seconds(gw)
    row = {"t": round(t, 2)}
    for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
        l = a.get_actor_location(); r = a.get_actor_rotation()
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        v = m.get_physics_linear_velocity() if m else unreal.Vector()
        row[a.get_actor_label()] = [round(l.x), round(l.y), round(l.z), round(r.pitch,1), round(r.roll,1), round(v.length(),1)]
    for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.Actor):
        lab=a.get_actor_label()
        if "TrafficVeh" in lab:
            l=a.get_actor_location()
            try: lane=a.get_editor_property("assigned_lane"); lane=lane.get_actor_label() if lane else None
            except Exception: lane=None
            try: dist=round(a.get_editor_property("distance_along_lane")); trav=round(a.get_editor_property("total_distance_traveled_cm"))
            except Exception: dist=trav=None
            row[lab]=[round(l.x), round(l.y), round(l.z), lane, dist, trav]
    log.append(row)
    if t > 60: unreal.unregister_slate_post_tick_callback(h[0])
h=[None]
h[0] = unreal.register_slate_post_tick_callback(sample)
builtins._ge129_log = log
builtins._ge129_h = h
print("started")
