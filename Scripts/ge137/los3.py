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
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):
    for c in a.get_components_by_class(unreal.InstancedStaticMeshComponent):
        sm = c.get_editor_property('static_mesh')
        if not sm or 'NorwaySpruce' not in sm.get_name(): continue
        for i in range(c.get_instance_count()):
            tr = c.get_instance_transform(i, True)
            l = tr.translation
            spr.append((l.x, l.y, l.z, tr.scale3d.z, sm.get_name()[-1]))
print('spruces', len(spr))
best=[]
for tx,ty,tz,sc,v in spr:
    if not (-60000 < tx < 20000 and -60000 < ty < 40000): continue
    for ai in range(0,360,45):
        ang=math.radians(ai)
        dist=1600.0
        sx, sy = tx+math.cos(ang)*dist, ty+math.sin(ang)*dist
        gl, gp = trace((sx,sy,tz+300.0),(sx,sy,tz-600.0))
        if gp is None or gl not in ('SC_Landscape_Schlossberg','SM_Strassen_Fahrbahn_v6','SM_Strassen_Buergersteige_v6'): continue
        gz=gp.z
        if abs(gz-tz) > 250: continue
        vx, vy = (tx-sx)/dist, (ty-sy)/dist
        cx, cy, cz = sx-vx*350.0, sy-vy*350.0, gz+170.0
        # camera should have open sky above
        up, upp = trace((cx,cy,cz+20.0),(cx,cy,cz+3000.0))
        if up is not None: continue
        ok=True
        for hz in (300.0, 900.0, 1500.0):
            hit, hp = trace((cx,cy,cz),(tx,ty,tz+hz))
            if hit is not None and 'Spruce' not in hit and 'Fichte' not in hit:
                ok=False
        if ok:
            best.append((v, round(tx), round(ty), round(tz), round(sc,2), ai, round(sx), round(sy), round(gz), gl))
            break
print('best', len(best))
for b in best[:25]: print(b)
