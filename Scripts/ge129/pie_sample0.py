import unreal, builtins
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
print("in_pie", les.is_in_play_in_editor())
log = []
def sample(dt):
    gw = ues.get_game_world()
    if not gw:
        return
    t = unreal.GameplayStatics.get_time_seconds(gw)
    row = [round(t, 2)]
    for a in sorted(unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn), key=lambda a: a.get_actor_label()):
        l = a.get_actor_location(); r = a.get_actor_rotation()
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        v = m.get_physics_linear_velocity()
        props = {}
        for p in ["bReset", "Previous Flip Check"]:
            try: props[p] = a.get_editor_property(p)
            except Exception: pass
        row.append((a.get_actor_label()[:12], round(l.x), round(l.y), round(l.z), round(r.pitch,1), round(r.roll,1), round(v.z,1), round(v.length(),1), props))
    log.append(row)
h = [None]
h[0] = unreal.register_slate_post_tick_callback(sample)
builtins._ge129_log = log
builtins._ge129_h = h
les.editor_request_begin_play()
print("sampler+begin")
