import unreal, math
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
pc = unreal.GameplayStatics.get_player_controller(w, 0)
pawn = pc.get_controlled_pawn()
print("controlled", pawn.get_class().get_name())
gx, gy = -942108.2, 167468.2
yaw = math.radians(-34.7)
fx, fy = math.cos(yaw), math.sin(yaw)
rx, ry = -math.sin(yaw), math.cos(yaw)
s, t = -18.0, 0.0
x = gx + fx*s*100 + rx*t*100
y = gy + fy*s*100 + ry*t*100
res = unreal.SystemLibrary.line_trace_multi(w, unreal.Vector(x,y,4600), unreal.Vector(x,y,2500), unreal.TraceTypeQuery.ECC_VISIBILITY, True, [pawn], unreal.DrawDebugTrace.NONE, True)
gz = 3900
for h in res or []:
    tt = h.to_tuple()
    if tt[0] and tt[9] and "Gantry" not in tt[9].get_actor_label():
        gz = tt[4].z
        print("ground", tt[9].get_actor_label(), round(gz,1))
        break
pawn.set_actor_location(unreal.Vector(x, y, gz+96), False, True)
pc.set_control_rotation(unreal.Rotator(0, -8, -34.7))
print("moved", pawn.get_actor_location())
