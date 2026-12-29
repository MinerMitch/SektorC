import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_actor_label(), pawn.get_class().get_name())
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
s, t = -15.0, 4.8
x = gx + fx*s*100 + rx*t*100
y = gy + fy*s*100 + ry*t*100
res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,4600), unreal.Vector(x,y,2500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
gz = None
for h in res or []:
    tt = h.to_tuple()
    if tt[0] and tt[9] and "Gantry" not in tt[9].get_actor_label():
        gz = tt[4].z
        print("ground", tt[9].get_actor_label(), round(gz,1))
        break
pawn.set_actor_location(unreal.Vector(x, y, gz + 96.0), False, True)
tx = gx + fx*(-1.0)*100 + rx*0.5*100
ty = gy + fy*(-1.0)*100 + ry*0.5*100
look = math.degrees(math.atan2(ty - y, tx - x))
pc.set_control_rotation(unreal.Rotator(0.0, -8.0, look))
print("moved", pawn.get_actor_location(), "look", round(look,1))
