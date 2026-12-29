import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
def trace(a, b, ignore):
    h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*a), unreal.Vector(*b), unreal.TraceTypeQuery.ECC_VISIBILITY, True, ignore, unreal.DrawDebugTrace.NONE, True)
    if h and h.to_tuple()[0]:
        t=h.to_tuple()
        return (t[9].get_actor_label() if t[9] else '?'), t[4]
    return None, None
def ground(x,y):
    lab, p = trace((x,y,30000.0),(x,y,-5000.0),[pawn])
    return (p.z if p else None), lab
targets = []
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if not sm or 'GE137' not in sm.get_name(): continue
        if not c.is_visible(): continue
        for i in range(c.get_instance_count()):
            l = c.get_instance_transform(i, True).translation
            d = math.hypot(l.x+16559, l.y+7214)
            if d < 20000:
                targets.append((sm.get_name(), l.x, l.y, l.z, d))
print('targets', len(targets))
good = []
for nm, tx, ty, tz, d in targets:
    for ai in range(0, 360, 30):
        ang = math.radians(ai)
        dist = 700.0 if 'Spruce' in nm else 450.0
        sx, sy = tx + math.cos(ang)*dist, ty + math.sin(ang)*dist
        gz, gl = ground(sx, sy)
        if gz is None: continue
        # camera behind pawn opposite view dir
        vx, vy = tx-sx, ty-sy
        L = math.hypot(vx, vy)
        vx, vy = vx/L, vy/L
        cx, cy = sx - vx*380.0, sy - vy*380.0
        cz = gz + 160.0
        lookz = tz + (900.0 if 'Spruce' in nm else 120.0)
        hit, hp = trace((cx, cy, cz), (tx, ty, lookz), [pawn])
        if hit is None:
            good.append((round(d), nm, round(tx), round(ty), round(tz), ai, round(sx), round(sy), round(gz), gl))
            break
good.sort()
for g in good[:30]: print(g)
print('good', len(good))
