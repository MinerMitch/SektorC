import unreal, math
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn=pc.get_controlled_pawn()
def trace(a,b):
    h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(*a), unreal.Vector(*b), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
    if h and h.to_tuple()[0]:
        t=h.to_tuple()
        return (t[9].get_actor_label() if t[9] else '?'), t[4]
    return None, None
tx, ty, tz = -9751.0, 976.0, 1997.0
for ai in range(0,360,15):
    ang = math.radians(ai)
    for dist in (900.0, 1400.0, 1900.0):
        sx, sy = tx+math.cos(ang)*dist, ty+math.sin(ang)*dist
        gl, gp = trace((sx,sy,tz+250.0),(sx,sy,tz-800.0))
        if gp is None: continue
        gz = gp.z
        vx, vy = tx-sx, ty-sy
        L = math.hypot(vx,vy)
        vx, vy = vx/L, vy/L
        cx, cy, cz = sx-vx*350.0, sy-vy*350.0, gz+170.0
        hit, hp = trace((cx,cy,cz),(tx,ty,tz+700.0))
        hit2, hp2 = trace((cx,cy,cz),(tx,ty,tz+1400.0))
        print(ai, int(dist), round(sx), round(sy), round(gz), gl, 'los700', hit, 'los1400', hit2)
