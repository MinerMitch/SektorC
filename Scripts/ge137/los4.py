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
tx, ty, tz = -25709.0, 35741.0, 639.0
for ai in range(0,360,30):
    ang=math.radians(ai)
    dist=650.0
    sx, sy = tx+math.cos(ang)*dist, ty+math.sin(ang)*dist
    gl, gp = trace((sx,sy,tz+250.0),(sx,sy,tz-500.0))
    if gp is None: continue
    gz=gp.z
    vx, vy = (tx-sx)/dist, (ty-sy)/dist
    cx, cy, cz = sx-vx*380.0, sy-vy*380.0, gz+160.0
    up, upp = trace((cx,cy,cz),(cx,cy,cz+2500.0))
    hit, hp = trace((cx,cy,cz),(tx,ty,tz+150.0))
    print(ai, round(sx), round(sy), round(gz), gl, 'up', up, 'los', hit)
