import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
def ground(x,y):
    h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,8000.0), unreal.Vector(x,y,-5000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
    if h and h.to_tuple()[0]:
        t=h.to_tuple()
        return t[4].z, (t[9].get_actor_label() if t[9] else '?')
    return None, None
rows=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if not sm or 'NorwaySpruce' not in sm.get_name(): continue
        for i in range(c.get_instance_count()):
            tr = c.get_instance_transform(i, True)
            l = tr.translation
            d = math.hypot(l.x+16559, l.y+7214)
            if d < 30000:
                gz, gl = ground(l.x, l.y)
                rows.append((round(d), sm.get_name()[-1], round(l.x), round(l.y), round(l.z), round(tr.scale3d.z,2), round(gz) if gz else None, gl, c.is_visible()))
rows.sort()
for r in rows[:45]: print(r)
