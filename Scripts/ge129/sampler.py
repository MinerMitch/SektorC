import unreal, builtins
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
gw = ues.get_game_world()
print("in_pie", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(), "t", unreal.GameplayStatics.get_time_seconds(gw) if gw else None)
log = []
def sample(dt):
    gw = ues.get_game_world()
    if not gw:
        return
    t = unreal.GameplayStatics.get_time_seconds(gw)
    row = {"t": round(t, 2)}
    for a in unreal.GameplayStatics.get_all_actors_of_class(gw, unreal.WheeledVehiclePawn):
        l = a.get_actor_location(); r = a.get_actor_rotation()
        m = a.get_component_by_class(unreal.SkeletalMeshComponent)
        v = m.get_physics_linear_velocity() if m else unreal.Vector()
        row[a.get_actor_label()] = [round(l.x), round(l.y), round(l.z), round(r.pitch,1), round(r.roll,1), round(v.length(),1)]
    p = unreal.GameplayStatics.get_player_pawn(gw, 0)
    row["pawn"] = p.get_class().get_name() + " " + str([round(p.get_actor_location().x), round(p.get_actor_location().y), round(p.get_actor_location().z)]) if p else None
    log.append(row)
    if len(log) > 2000:
        unreal.unregister_slate_post_tick_callback(h[0])
h = [None]
h[0] = unreal.register_slate_post_tick_callback(sample)
builtins._ge129_log = log
builtins._ge129_h = h
print("sampler on")
