import unreal, math, json, os
cfg = json.load(open('D:/SektorC/Scripts/ge137/place.json'))
w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc=unreal.GameplayStatics.get_player_controller(w,0)
pawn = pc.get_controlled_pawn()
tx, ty = cfg['tx'], cfg['ty']
dist = cfg.get('dist', 600.0)
ang = math.radians(cfg.get('ang', 0.0))
sx, sy = tx + math.cos(ang)*dist, ty + math.sin(ang)*dist
def trace(x,y):
    h=unreal.SystemLibrary.line_trace_single(w, unreal.Vector(x,y,30000.0), unreal.Vector(x,y,-5000.0), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
    if h and h.to_tuple()[0]:
        t=h.to_tuple(); return t[4].z, (t[9].get_actor_label() if t[9] else '?')
    return None, None
z, lbl = trace(sx, sy)
zt, lblt = trace(tx, ty)
print('stand', round(sx), round(sy), z, lbl, 'target z', zt, lblt)
if cfg['mode'] == 'foot':
    pawn.set_actor_location(unreal.Vector(sx, sy, (z or 2000) + 100.0), False, True)
    yaw = math.degrees(math.atan2(ty-sy, tx-sx))
    pitch = cfg.get('pitch', 5.0)
    pc.set_control_rotation(unreal.Rotator(0.0, pitch, yaw))
else:
    pawn.set_actor_location_and_rotation(unreal.Vector(sx, sy, (z or 2000) + 60.0), unreal.Rotator(0.0, 0.0, math.degrees(math.atan2(ty-sy, tx-sx)) + cfg.get('yawoff', 0.0)), False, True)
    m=pawn.get_component_by_class(unreal.SkeletalMeshComponent)
    if m:
        m.set_physics_linear_velocity(unreal.Vector(0,0,0), False)
print('pawn', pawn.get_actor_label(), pawn.get_actor_location(), 'ctrl', pc.get_control_rotation())
