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
spr=[]
others=[]
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if not sm: continue
        nm=sm.get_name()
        is_s = 'NorwaySpruce' in nm
        is_t = any(k in nm for k in ['Alder','Hornbeam','Birch','Oak','Eiche','Tree','Baum']) and not is_s
        if not (is_s or is_t): continue
        for i in range(c.get_instance_count()):
            l=c.get_instance_transform(i, True).translation
            if is_s: spr.append((l.x,l.y,l.z,nm[-1]))
            else: others.append((l.x,l.y))
print('spr', len(spr), 'others', len(others))
cell=2000.0
grid={}
for x,y in others:
    grid.setdefault((int(x//cell), int(y//cell)), []).append((x,y))
def nearest_other(x,y):
    best=1e9
    gx, gy = int(x//cell), int(y//cell)
    for ix in range(gx-3, gx+4):
        for iy in range(gy-3, gy+4):
            for ox, oy in grid.get((ix,iy), []):
                d=math.hypot(ox-x, oy-y)
                if d<best: best=d
    return best
cands=[]
for tx,ty,tz,v in spr:
    no = nearest_other(tx,ty)
    if no < 1400: continue
    for ai in range(0,360,45):
        ang=math.radians(ai)
        dist=1800.0
        sx, sy = tx+math.cos(ang)*dist, ty+math.sin(ang)*dist
        gl, gp = trace((sx,sy,tz+250.0),(sx,sy,tz-500.0))
        if gp is None or gl not in ('SC_Landscape_Schlossberg','SM_Strassen_Fahrbahn_v6','SM_Strassen_Buergersteige_v6'): continue
        gz=gp.z
        if abs(gz-tz)>300: continue
        vx, vy = (tx-sx)/dist, (ty-sy)/dist
        cx, cy, cz = sx-vx*400.0, sy-vy*400.0, gz+180.0
        up, upp = trace((cx,cy,cz),(cx,cy,cz+4000.0))
        if up is not None: continue
        blocked=False
        for hz in (200.0, 800.0, 1600.0):
            hit, hp = trace((cx,cy,cz),(tx,ty,tz+hz))
            if hit is not None and 'Fichte' not in hit and 'Spruce' not in hit:
                blocked=True
        if not blocked:
            cands.append((round(no), v, round(tx), round(ty), round(tz), ai, round(sx), round(sy), round(gz), gl))
            break
cands.sort(reverse=True)
print('cands', len(cands))
for c in cands[:20]: print(c)
