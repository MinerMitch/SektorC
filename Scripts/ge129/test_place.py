import unreal, builtins
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
try: unreal.unregister_slate_post_tick_callback(builtins._ge129_h[0])
except Exception: pass
log = []
def sample(dt):
    gw = ues.get_game_world()
    if not gw: return
    t = unreal.GameplayStatics.get_time_seconds(gw)
    row = [round(t, 2)]
    for a in sorted(unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn), key=lambda a: a.get_actor_label()):
        l = a.get_actor_location(); r = a.get_actor_rotation()
        v = a.get_component_by_class(unreal.SkeletalMeshComponent).get_physics_linear_velocity()
        ch = [c.get_collision_enabled() for c in a.get_components_by_class(unreal.StaticMeshComponent) if c.get_name() == "Chassis"]
        near = 99999
        for tv in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SektorCTrafficVehicle):
            q = tv.get_actor_location(); near = min(near, ((q.x-l.x)**2+(q.y-l.y)**2)**0.5)
        row.append((a.get_actor_label()[:10], round(l.x), round(l.y), round(l.z), round(r.pitch,1), round(r.roll,1), round(v.length(),1), str(ch[0])[-12:] if ch else "", round(near)))
    log.append(row)
h = [None]
h[0] = unreal.register_slate_post_tick_callback(sample)
builtins._ge129_log = log
builtins._ge129_h = h
les.editor_request_begin_play()
print("started")
