import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
car=pc.get_controlled_pawn()
pl=car.get_actor_location()
print('car', car.get_actor_label(), pl, 'speed', car.get_velocity().length())
h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(pl.x,pl.y,pl.z+200.0), unreal.Vector(pl.x,pl.y,pl.z-500.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [car], unreal.DrawDebugTrace.NONE, True)
if h and h.to_tuple()[0]:
    t=h.to_tuple()
    print('under', t[9].get_actor_label() if t[9] else None, t[4].z)
res=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm=c.get_editor_property('static_mesh')
        if not sm: continue
        nm=sm.get_name()
        if 'GE137' not in nm: continue
        for i in range(c.get_instance_count()):
            l=c.get_instance_transform(i, True).translation
            d=math.hypot(l.x-pl.x, l.y-pl.y)
            if d<4000:
                res.append((round(d), nm, round(l.x), round(l.y), round(l.z)))
res.sort()
for r in res[:15]: print(r)
