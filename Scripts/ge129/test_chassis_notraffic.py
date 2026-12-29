import unreal, builtins
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
try: unreal.unregister_slate_post_tick_callback(builtins._ge129_h[0])
except Exception: pass
MODE = "chassis_notraffic"
log = []
state = {"done": False}
def sample(dt):
    gw = ues.get_game_world()
    if not gw: return
    t = unreal.GameplayStatics.get_time_seconds(gw)
    off = None
    for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
        if "Offroad" in a.get_actor_label(): off = a
    if off is None: return
    if not state["done"]:
        state["done"] = True
        if MODE in ("chassis", "chassis_notraffic"):
            for c in off.get_components_by_class(unreal.StaticMeshComponent):
                if c.get_name() == "Chassis":
                    c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        if MODE in ("notraffic", "chassis_notraffic"):
            for tv in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SektorCTrafficVehicle):
                tv.set_actor_enable_collision(False)
                tv.set_actor_hidden_in_game(True)
            for tm in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SektorCTrafficManager):
                tm.set_actor_tick_enabled(False)
    l = off.get_actor_location(); r = off.get_actor_rotation()
    v = off.get_component_by_class(unreal.SkeletalMeshComponent).get_physics_linear_velocity()
    near = []
    for tv in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.SektorCTrafficVehicle):
        q = tv.get_actor_location(); d = ((q.x-l.x)**2+(q.y-l.y)**2)**0.5
        if d < 900: near.append((tv.get_actor_label()[-2:], round(d)))
    log.append([round(t, 2), round(l.x), round(l.y), round(l.z), round(r.pitch,1), round(r.roll,1), round(v.z,1), near])
h = [None]
h[0] = unreal.register_slate_post_tick_callback(sample)
builtins._ge129_log = log
builtins._ge129_h = h
les.editor_request_begin_play()
print("started", MODE)
